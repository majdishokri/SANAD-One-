// New fixed-point IRLS research candidate, NOT original ANT or HOK.
function benchmark(csv){
 const parse=line=>{let v="",q=false,a=[];for(let i=0;i<line.length;i++){let c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++}else q=!q}else if(c===','&&!q){a.push(v);v=""}else v+=c}if(q)throw Error("invalid quote");a.push(v);return a};
 const lines=csv.trimEnd().split(/\r?\n/),h=parse(lines.shift().replace(/^\uFEFF/,"")),ix=Object.fromEntries(h.map((v,i)=>[v,i]));
 const features=["site_latitude","site_longitude","hour","sulphurdioxide_so2_column_number_density","carbonmonoxide_co_column_number_density","nitrogendioxide_tropospheric_no2_column_number_density","formaldehyde_tropospheric_hcho_column_number_density","uvaerosolindex_absorbing_aerosol_index","ozone_o3_column_number_density","uvaerosollayerheight_aerosol_optical_depth","cloud_cloud_fraction"];
 if(new Set(h).size!==h.length||["id","date","city","pm2_5",...features].some(v=>!(v in ix)))throw Error("invalid schema");
 const num=v=>v.trim()!==""&&Number.isFinite(Number(v))?Number(v):null,ids=new Set(),rows=[];
 for(const l of lines){const a=parse(l);if(a.length!==h.length)throw Error("ragged row");const id=a[ix.id],date=a[ix.date],city=a[ix.city],y=num(a[ix.pm2_5]);if(!id||ids.has(id)||!city||!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(Date.parse(date))||new Date(date).toISOString().slice(0,10)!==date||y===null||y<0)throw Error("invalid row");ids.add(id);rows.push({date,city,y,x:features.map(v=>num(a[ix[v]]))})}
 const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
 const dates=[...new Set(rows.map(r=>r.date))].sort();if(dates.length<10)throw Error("insufficient dates");
 const cut=dates[Math.floor(dates.length*.8)],train=rows.filter(r=>r.date<cut),test=rows.filter(r=>r.date>=cut);
 function fit(train,delta){
  const cities=[...new Set(train.map(r=>r.city))].sort(),stats=features.map((_,j)=>{const a=train.map(r=>r.x[j]).filter(v=>v!==null),m=a.length?mean(a):0;return [m,a.length?Math.sqrt(mean(a.map(v=>(v-m)**2)))||1:1]});
  const encode=r=>[1,...cities.map(c=>+(r.city===c)),...r.x.map((v,j)=>v===null?0:(v-stats[j][0])/stats[j][1]),...r.x.map(v=>+(v===null))];
  const X=train.map(encode),p=X[0].length, dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
  function solve(weights){const A=Array.from({length:p},()=>Array(p+1).fill(0));for(let n=0;n<X.length;n++){const x=X[n],w=weights[n];for(let i=0;i<p;i++){for(let j=0;j<p;j++)A[i][j]+=w*x[i]*x[j];A[i][p]+=w*x[i]*train[n].y}}for(let i=1;i<p;i++)A[i][i]+=10;
   for(let i=0;i<p;i++){let pivot=i;for(let j=i+1;j<p;j++)if(Math.abs(A[j][i])>Math.abs(A[pivot][i]))pivot=j;[A[i],A[pivot]]=[A[pivot],A[i]];let d=A[i][i];if(Math.abs(d)<1e-12)throw Error("singular");for(let j=i;j<=p;j++)A[i][j]/=d;for(let k=0;k<p;k++)if(k!==i){let f=A[k][i];for(let j=i;j<=p;j++)A[k][j]-=f*A[i][j]}}
   return A.map(r=>r[p])}
  let w=solve(train.map(()=>1)),iterations=0,step=0,converged=delta===null;
  if(delta!==null){for(let i=0;i<100;i++){const nw=solve(X.map((x,j)=>Math.min(1,delta/Math.max(1e-12,Math.abs(dot(x,w)-train[j].y)))));step=Math.max(...nw.map((v,j)=>Math.abs(v-w[j])));w=nw;iterations=i+1;if(step<1e-7){converged=true;break}}}
  return {predict:r=>Math.max(0,dot(encode(r),w)),iterations,step,converged};
 }
 const metrics=(rs,m)=>{const e=rs.map(r=>m.predict(r)-r.y);return {n:rs.length,rmse:Math.sqrt(mean(e.map(x=>x*x))),mae:mean(e.map(Math.abs)),bias:mean(e)}};
 // Select Huber threshold only on an inner chronological split of the training partition.
 const innerDates=dates.filter(d=>d<cut),innerCut=innerDates[Math.floor(innerDates.length*.8)],innerTrain=train.filter(r=>r.date<innerCut),innerVal=train.filter(r=>r.date>=innerCut);
 const trials=[10,20,40,80].map(delta=>{const m=fit(innerTrain,delta);return {delta,...metrics(innerVal,m),converged:m.converged}}).sort((a,b)=>a.rmse-b.rmse||a.delta-b.delta);
 const delta=trials[0].delta,base=fit(train,null),candidate=fit(train,delta);
 return {scope:"Exploratory retrospective PM2.5 estimation; previously reported outer holdout reused; not independent confirmation or future forecasting",source_rows:rows.length,train_rows:train.length,holdout_rows:test.length,holdout_start:cut,holdout_end:dates.at(-1),inner_cut:innerCut,inner_train:innerTrain.length,inner_validation:innerVal.length,selection_metric:"inner validation RMSE",inner_trials:trials,selected_delta:delta,ridge_penalty:10,features,models:{ridge:metrics(test,base),huber_irls:metrics(test,candidate)},convergence:{iterations:candidate.iterations,max_coefficient_step:candidate.step,converged:candidate.converged},per_city:Object.fromEntries([...new Set(test.map(r=>r.city))].sort().map(city=>[city,{ridge:metrics(test.filter(r=>r.city===city),base),huber_irls:metrics(test.filter(r=>r.city===city),candidate)}]))};
}
module.exports={benchmark};
if(require.main===module){const fs=require('node:fs'),crypto=require('node:crypto');const bytes=fs.readFileSync(process.argv[2]);const r=benchmark(bytes.toString('utf8'));r.sha256=crypto.createHash('sha256').update(bytes).digest('hex');console.log(JSON.stringify(r,null,2))}
