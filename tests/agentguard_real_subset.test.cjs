const assert=require('node:assert/strict');const {test}=require('node:test');
const fs=require('node:fs'),crypto=require('node:crypto');
const workflow=require('../sanad_one/multi_agent.cjs');const {routeAndRun,loadCoordinator}=require('../sanad_one/agentguard_router.cjs');
const input=process.env.SANAD_AIRQO_CSV,solverPath=process.env.SANAD_AGENTGUARD_SOLVER;
if(!input||!solverPath)throw Error('Set SANAD_AIRQO_CSV and SANAD_AGENTGUARD_SOLVER');
const bytes=fs.readFileSync(input),sourceHash=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
if(sourceHash!=='9365f5dc418d0c7ac68be496f4312380d275c08a')throw Error('Expected exact AirQo source blob');
const cities=['Kampala','Lagos','Nairobi','Bujumbura'],counts=new Map(),rows=[];
for(const r of workflow.parseData(bytes.toString('utf8')))if(cities.includes(r.city)&&r.date.startsWith('2023-12-')&&(counts.get(r.city)||0)<8){counts.set(r.city,(counts.get(r.city)||0)+1);rows.push(r);}
assert.equal(rows.length,32);
const goals=[{kind:'compare',cities,month:'2023-12'},{kind:'audit',cities,month:'2023-12',budget:2}],base={rows,goals,allowedCities:new Set(cities),source:sourceHash+':32-row-subset',workflow};
const solver=()=>loadCoordinator(solverPath,true);
function cleanCheck(r,mode,passes){assert.equal(r.decision,'ACCEPT');assert.equal(r.reservedPasses,passes);assert.deepEqual(r.routing.map(x=>x.mode),[mode,mode]);assert.equal(r.published[0].highest_observed_sample_mean,'Lagos');assert.equal(r.published[0].summaries.reduce((n,x)=>n+x.count,0),32);assert.deepEqual(r.published[1].allocation.selected,['Bujumbura','Kampala']);assert.equal(r.published[1].allocation.covered_rows,16);}
test('native router + original urban workflow single-pass',async()=>cleanCheck(routeAndRun({...base,solve:await solver(),policy:{maxPasses:2,requireRetry:false}}),'single',2));
test('native router + original urban workflow retry',async()=>cleanCheck(routeAndRun({...base,solve:await solver(),policy:{maxPasses:4,requireRetry:true}}),'multi',4));
test('native router + original urban workflow transient corruption',async()=>{const w={...workflow,run:(r,g,a,s,o)=>workflow.run(r,g,a,s,{...o,inject:(report,attempt)=>attempt===1?{...report,source:'tampered'}:report})};cleanCheck(routeAndRun({...base,workflow:w,solve:await solver(),policy:{maxPasses:4,requireRetry:true}}),'multi',4);});
test('native router + original urban workflow persistent corruption',async()=>{const w={...workflow,run:(r,g,a,s,o)=>workflow.run(r,g,a,s,{...o,inject:report=>({...report,source:'tampered'})})};const r=routeAndRun({...base,workflow:w,solve:await solver(),policy:{maxPasses:4,requireRetry:true}});assert.equal(r.decision,'REJECT');assert.deepEqual(r.published,[]);});
test('native router rejects unauthorized city',async()=>{const r=routeAndRun({...base,allowedCities:new Set(['Kampala']),solve:await solver(),policy:{maxPasses:4,requireRetry:true}});assert.equal(r.decision,'REJECT');assert.deepEqual(r.published,[]);});
test('native router rejects insufficient budget',async()=>{const r=routeAndRun({...base,solve:await solver(),policy:{maxPasses:3,requireRetry:true}});assert.equal(r.reasonCode,'PASS_BUDGET_INSUFFICIENT');assert.deepEqual(r.published,[]);});
