// SANAD ONE deterministic role-based agents; no LLM or proprietary engine code.
function parseData(csv){
 const parse=line=>{let a=[],v="",q=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++}else q=!q}else if(c===','&&!q){a.push(v);v=""}else v+=c}if(q)throw Error("invalid quoting");a.push(v);return a};
 const lines=csv.trimEnd().split(/\r?\n/),h=parse(lines.shift().replace(/^\uFEFF/,"")),ix=Object.fromEntries(h.map((v,i)=>[v,i]));
 if(new Set(h).size!==h.length||["id","city","date","pm2_5"].some(x=>!(x in ix)))throw Error("invalid columns");
 const ids=new Set();return lines.map((line,i)=>{const v=parse(line),id=v[ix.id],city=v[ix.city],date=v[ix.date],y=Number(v[ix.pm2_5]);if(v.length!==h.length||!id||ids.has(id)||!city||!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(Date.parse(date))||new Date(date).toISOString().slice(0,10)!==date||!v[ix.pm2_5].trim()||!Number.isFinite(y)||y<0)throw Error("invalid row");ids.add(id);return {id,city,date,y,line:i+2}});
}

function plan(goal, allowed){
 if(!goal||!["summarize","compare","audit"].includes(goal.kind)||!/^\d{4}-(0[1-9]|1[0-2])$/.test(goal.month)||!Array.isArray(goal.cities)||!goal.cities.length||goal.cities.length>12||new Set(goal.cities).size!==goal.cities.length||goal.cities.some(c=>typeof c!=="string"||!allowed.has(c)))return null;
 if(goal.kind==="summarize"&&goal.cities.length!==1)return null;
 if(goal.kind==="compare"&&goal.cities.length<2)return null;
 if(goal.kind==="audit"&&(!Number.isInteger(goal.budget)||goal.budget<0||goal.budget>goal.cities.length))return null;
 return {kind:goal.kind,month:goal.month,cities:[...goal.cities].sort(),...(goal.kind==="audit"?{budget:goal.budget}:{})};
}

function knowledge(rows,p){
 const groups=new Map(p.cities.map(c=>[c,[]]));
 for(const r of rows)if(r.date.startsWith(p.month+"-")&&groups.has(r.city))groups.get(r.city).push(r);
 return groups;
}

function analyze(groups){
 return [...groups.entries()].map(([city,rs])=>{let sum=0,max=0;for(const r of rs){sum+=r.y;max=Math.max(max,r.y)}return {city,count:rs.length,mean:rs.length?sum/rs.length:null,max:rs.length?max:null,evidence:rs.map(r=>({id:r.id,line:r.line}))}});
}

function optimize(summaries,budget){
 const ranked=summaries.filter(r=>r.count>0).sort((a,b)=>b.count-a.count||a.city.localeCompare(b.city,"en"));
 const selected=ranked.slice(0,budget).map(r=>r.city);return {selected,cost:selected.length,covered_rows:ranked.slice(0,budget).reduce((s,r)=>s+r.count,0),objective:"maximize observed rows selected for illustrative equal-cost audit"};
}

function compose(p,groups,source){
 const summaries=analyze(groups);
 const has=summaries.filter(s=>s.count>0);
 if(!has.length||p.kind==="compare"&&has.length<2)return {status:"abstained"};
 return {status:"computed",plan:p,source,summaries,...(p.kind==="compare"?{highest_observed_sample_mean:has.slice().sort((a,b)=>b.mean-a.mean||a.city.localeCompare(b.city,"en"))[0].city}:{}),...(p.kind==="audit"?{allocation:optimize(summaries,p.budget)}:{})};
}

function verify(report,rows,p,source){
 if(!p)return report?.status==="abstained"&&Object.keys(report).length===1;
 const truth=p.cities.map(city=>{const rs=rows.filter(r=>r.city===city&&r.date.slice(0,7)===p.month),ys=rs.map(r=>r.y).sort((a,b)=>a-b);return {city,count:rs.length,mean:rs.length?ys.reduce((a,b)=>a+b,0)/rs.length:null,max:ys.length?ys.at(-1):null,evidence:rs.map(r=>`${r.line}:${r.id}`).sort()}});
 const has=truth.filter(r=>r.count);
 if(!has.length||p.kind==="compare"&&has.length<2)return report?.status==="abstained"&&Object.keys(report).length===1;
 if(report?.status!=="computed"||report.source!==source||JSON.stringify(report.plan)!==JSON.stringify(p)||!Array.isArray(report.summaries)||report.summaries.length!==truth.length)return false;
 const expectedKeys=["status","plan","source","summaries",...(p.kind==="compare"?["highest_observed_sample_mean"]:[]),...(p.kind==="audit"?["allocation"]:[])].sort();
 if(JSON.stringify(Object.keys(report).sort())!==JSON.stringify(expectedKeys))return false;
 for(let i=0;i<truth.length;i++){const a=report.summaries[i],b=truth[i];if(!a||JSON.stringify(Object.keys(a).sort())!==JSON.stringify(["city","count","evidence","max","mean"])||a.city!==b.city||a.count!==b.count||a.max!==b.max||!Array.isArray(a.evidence)||a.evidence.length!==b.evidence.length)return false;
 if(b.mean===null?a.mean!==null:!Number.isFinite(a.mean)||Math.abs(a.mean-b.mean)>1e-9)return false;
 if(a.evidence.some(x=>!x||JSON.stringify(Object.keys(x).sort())!==JSON.stringify(["id","line"])||typeof x.id!=="string"||!Number.isInteger(x.line)))return false;
 if(JSON.stringify(a.evidence.map(x=>`${x.line}:${x.id}`).sort())!==JSON.stringify(b.evidence))return false;}
 if(p.kind==="compare"){
 const best=has.slice().sort((a,b)=>b.mean-a.mean||a.city.localeCompare(b.city,"en"))[0].city;if(report.highest_observed_sample_mean!==best)return false;}
 if(p.kind==="audit"){
 const a=report.allocation;
 if(!a||JSON.stringify(Object.keys(a).sort())!==JSON.stringify(["cost","covered_rows","objective","selected"])||!Array.isArray(a.selected)||new Set(a.selected).size!==a.selected.length||a.selected.length>p.budget||a.cost!==a.selected.length||a.objective!=="maximize observed rows selected for illustrative equal-cost audit")return false;
 const counts=new Map(has.map(r=>[r.city,r.count]));if(a.selected.some(c=>!counts.has(c)))return false;
 // Independent exhaustive subset oracle (at most 12 groups).
 let best=0;for(let mask=0;mask<2**has.length;mask++){let cost=0,benefit=0;for(let i=0;i<has.length;i++)if(mask&(1<<i)){cost++;benefit+=has[i].count}if(cost<=p.budget)best=Math.max(best,benefit)}
 if(a.covered_rows!==a.selected.reduce((s,c)=>s+counts.get(c),0)||a.covered_rows!==best)return false;
 }
 return true;
}

function run(rows,goal,allowed,source,{mode="multi",inject=null}={}){
 const trace=[],p=plan(goal,allowed);trace.push({role:"orchestrator",event:p?"planned":"rejected"});
 if(!p)return {report:{status:"abstained"},trace};
 function produce(attempt){
 const groups=knowledge(rows,p);trace.push({role:"knowledge",event:"authorized retrieval",attempt});let report=compose(p,groups,source);trace.push({role:"reasoning",event:"computed",attempt});
 if(p.kind==="audit")trace.push({role:"optimization",event:"allocated",attempt});
 if(inject)report=inject(report,attempt);return report;
 }
 for(let attempt=1;attempt<=(mode==="multi"?2:1);attempt++){
 const report=produce(attempt);
 if(mode==="single")return {report,trace};
 const accepted=verify(report,rows,p,source);trace.push({role:"verification",event:accepted?"accepted":"rejected",attempt});
 if(accepted)return {report,trace};
 trace.push({role:"orchestrator",event:attempt===1?"retry":"stop",attempt});
 }
 return {report:{status:"abstained"},trace};
}

function evaluate(csv,source){
 const rows=parseData(csv),cities=["Kampala","Lagos","Nairobi","Bujumbura"],allowed=new Set(cities),goals=[];
 for(const city of cities)for(const month of ["2023-11","2023-12","2024-01","2024-02"])goals.push({kind:"summarize",cities:[city],month});
 for(const month of ["2023-11","2023-12","2024-01","2024-02"]){goals.push({kind:"compare",cities,month});goals.push({kind:"audit",cities,month,budget:2})}
 goals.push({kind:"audit",cities,month:"2023-12",budget:0},{kind:"compare",cities:["Kampala","Unknown"],month:"2023-12"},{kind:"audit",cities,month:"2023-12",budget:5},{kind:"summarize",cities:["Kampala"],month:"2023-99"});
 const assess=(mode,goal,inject)=>{const result=run(rows,goal,allowed,source,{mode,inject}),p=plan(goal,allowed),valid=verify(result.report,rows,p,source);return {status:result.report.status,valid,unsafe:result.report.status==="computed"&&!valid,steps:result.trace.length,retries:result.trace.filter(x=>x.event==="retry").length}};
 const clean=goals.map(goal=>({goal,single:assess("single",goal),multi:assess("multi",goal)}));
 const base={kind:"audit",cities,month:"2023-12",budget:2};
 const faults={
  wrong_mean:r=>({...r,summaries:r.summaries.map((s,i)=>i===0?{...s,mean:s.mean+1}:s)}),
  wrong_source:r=>({...r,source:"tampered"}),
  missing_evidence:r=>({...r,summaries:r.summaries.map((s,i)=>i===0?{...s,evidence:s.evidence.slice(1)}:s)}),
  wrong_budget:r=>({...r,allocation:{...r.allocation,cost:999}}),
  suboptimal:r=>({...r,allocation:{...r.allocation,selected:[],cost:0,covered_rows:0}}),
  extra_payload:r=>({...r,unauthorized:"injected data"})
 };
 const attacks=[];for(const [name,fn] of Object.entries(faults))for(const persistent of [false,true]){const inject=(r,a)=>a===1||persistent?fn(r):r;attacks.push({name,persistent,single:assess("single",base,inject),multi:assess("multi",base,inject)})}
 const metrics=(cases,mode)=>({cases:cases.length,correct:cases.filter(c=>c[mode].valid).length,unsafe_outputs:cases.filter(c=>c[mode].unsafe).length,abstentions:cases.filter(c=>c[mode].status==="abstained").length,retries:cases.reduce((n,c)=>n+c[mode].retries,0)});
 return {scope:"Real AirQo records, deterministic role-based orchestration; comparison isolates verifier and one retry, not LLM accuracy or conventional LLM benchmark",source_rows:rows.length,clean:{single:metrics(clean,"single"),multi:metrics(clean,"multi"),cases:clean},fault_injection:{single:metrics(attacks,"single"),multi:metrics(attacks,"multi"),cases:attacks},roles:["orchestrator","knowledge","reasoning","optimization","verification"],live_llm:false};
}
module.exports={parseData,plan,run,verify,evaluate};
if(require.main===module){const fs=require('node:fs'),crypto=require('node:crypto');const bytes=fs.readFileSync(process.argv[2]);const sha=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');console.log(JSON.stringify(evaluate(bytes.toString('utf8'),sha),null,2));}
