// Deterministic retrospective benchmark; no external dependencies.
function evaluateCsv(csv){
  const parse=(line)=>{const a=[];let v="",q=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++}else q=!q}else if(c===','&&!q){a.push(v);v=""}else v+=c}if(q)throw Error("multiline/invalid quoted row");a.push(v);return a};
  const lines=csv.trimEnd().split(/\r?\n/),header=parse(lines.shift().replace(/^\uFEFF/,""));
  const features=["site_latitude","site_longitude","hour","sulphurdioxide_so2_column_number_density","carbonmonoxide_co_column_number_density","nitrogendioxide_tropospheric_no2_column_number_density","formaldehyde_tropospheric_hcho_column_number_density","uvaerosolindex_absorbing_aerosol_index","ozone_o3_column_number_density","uvaerosollayerheight_aerosol_optical_depth","cloud_cloud_fraction"];
  const required=["id","city","date","pm2_5",...features];if(new Set(header).size!==header.length||required.some(x=>!header.includes(x)))throw Error("invalid schema");
  const ix=Object.fromEntries(header.map((x,i)=>[x,i])),seen=new Set();let dropped=0;
  const num=s=>s.trim()!==""&&Number.isFinite(Number(s))?Number(s):null;
  const rows=[];for(const line of lines){const a=parse(line);if(a.length!==header.length)throw Error("ragged CSV");
    const id=a[ix.id],city=a[ix.city],date=a[ix.date],y=num(a[ix.pm2_5]);if(!id||seen.has(id))throw Error("missing/duplicate ID");seen.add(id);
    if(!city||!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(Date.parse(date))||new Date(date).toISOString().slice(0,10)!==date||y===null||y<0){dropped++;continue}
    rows.push({city,date,y,x:features.map(f=>num(a[ix[f]]))});
  }
  const dates=[...new Set(rows.map(r=>r.date))].sort();if(dates.length<5)throw Error("insufficient dates");
  const cut=dates[Math.floor(dates.length*.8)],train=rows.filter(r=>r.date<cut),test=rows.filter(r=>r.date>=cut);
  if(!train.length||!test.length)throw Error("empty split");
  const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
  const mu=mean(train.map(r=>r.y)),cities=[...new Set(train.map(r=>r.city))].sort(),cityMean=Object.fromEntries(cities.map(c=>[c,mean(train.filter(r=>r.city===c).map(r=>r.y))]));
  const stats=features.map((_,j)=>{const a=train.map(r=>r.x[j]).filter(v=>v!==null);const m=a.length?mean(a):0;return [m,a.length?Math.sqrt(mean(a.map(v=>(v-m)**2)))||1:1]});
  const encode=r=>[1,...cities.map(c=>+(r.city===c)),...r.x.map((v,j)=>v===null?0:(v-stats[j][0])/stats[j][1]),...r.x.map(v=>+(v===null))];
  const p=encode(train[0]).length,A=Array.from({length:p},()=>Array(p+1).fill(0));
  for(const r of train){const x=encode(r);for(let i=0;i<p;i++){for(let j=0;j<p;j++)A[i][j]+=x[i]*x[j];A[i][p]+=x[i]*r.y}}
  for(let i=1;i<p;i++)A[i][i]+=10;
  for(let i=0;i<p;i++){let pivot=i;for(let j=i+1;j<p;j++)if(Math.abs(A[j][i])>Math.abs(A[pivot][i]))pivot=j;[A[i],A[pivot]]=[A[pivot],A[i]];const d=A[i][i];if(Math.abs(d)<1e-12)throw Error("singular regression");for(let j=i;j<=p;j++)A[i][j]/=d;for(let k=0;k<p;k++)if(k!==i){const f=A[k][i];for(let j=i;j<=p;j++)A[k][j]-=f*A[i][j]}}
  const w=A.map(r=>r[p]),predict={global_mean:r=>mu,city_mean:r=>cityMean[r.city]??mu,ridge_satellite:r=>Math.max(0,encode(r).reduce((s,x,i)=>s+x*w[i],0))};
  const metrics=(rs,fn)=>{const e=rs.map(r=>fn(r)-r.y);return {n:rs.length,rmse:Math.sqrt(mean(e.map(v=>v*v))),mae:mean(e.map(Math.abs)),bias:mean(e)}};
  const scores=Object.fromEntries(Object.entries(predict).map(([k,v])=>[k,metrics(test,v)]));
  const perCity=Object.fromEntries([...new Set(test.map(r=>r.city))].sort().map(c=>[c,Object.fromEntries(Object.entries(predict).map(([k,v])=>[k,metrics(test.filter(r=>r.city===c),v)]))]));
  return {scope:"Retrospective PM2.5 estimation on mirrored Zindi training labels; chronological holdout, not official leaderboard or future forecast",source_rows:lines.length,excluded_invalid:dropped,train_rows:train.length,holdout_rows:test.length,train_date_min:dates[0],holdout_start:cut,holdout_end:dates.at(-1),train_cities:cities,features,split:"first 80% of distinct dates train, remaining dates holdout; same timestamp never crosses split",ridge_penalty:10,models:scores,per_city:perCity};
}
module.exports={evaluateCsv};
if(require.main===module){const fs=require('node:fs');const crypto=require('node:crypto');const path=process.argv[2];if(!path)throw Error('usage: node benchmarks/airqo.cjs /path/to/Train.csv');const bytes=fs.readFileSync(path);const sha=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');const report=evaluateCsv(bytes.toString('utf8'));report.source={git_blob_sha1:sha,sha256:crypto.createHash('sha256').update(bytes).digest('hex')};console.log(JSON.stringify(report,null,2))}
