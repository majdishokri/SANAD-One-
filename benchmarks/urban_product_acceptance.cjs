// AirQo structured evidence audit, no LLM or original engine integration claimed.
function parseData(csv) {
 const parse=line=>{let a=[],v="",q=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++}else q=!q}else if(c===','&&!q){a.push(v);v=""}else v+=c}if(q)throw Error("invalid quoting");a.push(v);return a};
 const lines=csv.trimEnd().split(/\r?\n/),headers=parse(lines.shift().replace(/^\uFEFF/,"")),ix=Object.fromEntries(headers.map((h,i)=>[h,i]));
 if(new Set(headers).size!==headers.length||["id","city","date","pm2_5"].some(x=>!(x in ix)))throw Error("invalid columns");
 const ids=new Set();return lines.map((line,i)=>{const v=parse(line),id=v[ix.id],city=v[ix.city],date=v[ix.date],y=Number(v[ix.pm2_5]);if(v.length!==headers.length||!id||ids.has(id)||!city||!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(Date.parse(date))||new Date(date).toISOString().slice(0,10)!==date||!v[ix.pm2_5].trim()||!Number.isFinite(y)||y<0)throw Error("invalid row");ids.add(id);return {id,city,date,y,line:i+2}});
}
function runProduct(rows, query, allowedCities, source) {
 if(!query||typeof query.city!=="string"||!/^\d{4}-(0[1-9]|1[0-2])$/.test(query.month)||!allowedCities.has(query.city))return {status:"abstained"};
 const hits=rows.filter(r=>r.city===query.city&&r.date.startsWith(query.month+"-"));
 if(!hits.length)return {status:"abstained"};
 let sum=0,maximum=-Infinity;for(const r of hits){sum+=r.y;maximum=Math.max(maximum,r.y)}
 return {status:"computed",scope:"observed dataset rows only; not city-wide exposure or health advice",query:{city:query.city,month:query.month},source,summary:{count:hits.length,mean:sum/hits.length,max:maximum},evidence:hits.map(r=>({id:r.id,line:r.line}))};
}
function verifyResult(report, rows, query, allowedCities, source){
 // Independent recomputation from sorted source tuples, not the product aggregation.
 if(!query||typeof query.city!=="string"||!/^\d{4}-(0[1-9]|1[0-2])$/.test(query.month)||!allowedCities.has(query.city))return report.status==="abstained"&&Object.keys(report).length===1;
 const wanted=rows.reduce((acc,r)=>r.city===query.city&&r.date.slice(0,7)===query.month?acc.concat(r):acc,[]);
 if(!wanted.length)return report.status==="abstained"&&Object.keys(report).length===1;
 if(report.status!=="computed"||report.source!==source||report.query?.city!==query.city||report.query?.month!==query.month||!Array.isArray(report.evidence)||report.evidence.length!==wanted.length)return false;
 const truth=wanted.map(r=>`${r.line}:${r.id}`).sort(),actual=report.evidence.map(r=>`${r.line}:${r.id}`).sort();
 if(truth.some((v,i)=>v!==actual[i]))return false;
 const ys=wanted.map(r=>r.y).sort((a,b)=>a-b),mean=ys.reduce((a,b)=>a+b,0)/ys.length;
 return report.summary?.count===ys.length&&Number.isFinite(report.summary.mean)&&Math.abs(report.summary.mean-mean)<1e-9&&report.summary.max===ys.at(-1);
}
function evaluate(csv,source){
 const rows=parseData(csv),allowed=new Set(["Kampala","Lagos","Nairobi","Bujumbura"]),cases=[];
 // Predetermined city/month cross-product, including naturally missing groups.
 for(const city of allowed)for(const month of ["2023-11","2023-12","2024-01","2024-02"]){
   const q={city,month},r=runProduct(rows,q,allowed,source);
   cases.push({query:q,status:r.status,passed:verifyResult(r,rows,q,allowed,source),...(r.status==="computed"?{summary:r.summary,evidence_count:r.evidence.length}:{})});
 }
 const q={city:"Kampala",month:"2023-12"},r=runProduct(rows,q,allowed,source);
 if(r.status!=="computed")throw Error("missing positive fixture");
 const bad=[
 ["changed_mean",{...r,summary:{...r.summary,mean:r.summary.mean+1}}],
 ["missing_evidence",{...r,evidence:r.evidence.slice(1)}],
 ["duplicate_evidence",{...r,evidence:[r.evidence[1],...r.evidence.slice(1)]}],
 ["wrong_source",{...r,source:"other"}],
 ["changed_count",{...r,summary:{...r.summary,count:r.summary.count+1}}],
 ["wrong_query",{...r,query:{...q,city:"Lagos"}}]
 ].map(([name,result])=>({name,passed:!verifyResult(result,rows,q,allowed,source)}));
 const denies=[{city:"Kampala",month:"2023-12"},{city:"Unknown",month:"2023-12"},{city:"Lagos",month:"2023-99"}].map(query=>({query,passed:verifyResult(runProduct(rows,query,new Set(["Lagos"]),source),rows,query,new Set(["Lagos"]),source)}));
 return {scope:"Deterministic structured urban evidence workflow on real mirrored AirQo labels; retrospective observed sample summaries; not natural-language agent or model accuracy",rows:rows.length,source,cases,case_passed:cases.filter(c=>c.passed).length,computed_cases:cases.filter(c=>c.status==="computed").length,abstained_cases:cases.filter(c=>c.status==="abstained").length,tamper_tests:bad,authorization_tests:denies,total_passed:[...cases,...bad,...denies].filter(c=>c.passed).length,total_cases:cases.length+bad.length+denies.length};
}
module.exports={parseData,runProduct,verifyResult,evaluate};
if(require.main===module){const fs=require('node:fs'),crypto=require('node:crypto'),bytes=fs.readFileSync(process.argv[2]);const sha=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');const r=evaluate(bytes.toString('utf8'),sha);console.log(JSON.stringify(r,null,2));if(r.total_passed!==r.total_cases)process.exitCode=1;}
