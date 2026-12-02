// Local adapter: the original private AgentGuard solver is not distributed.
const fs=require('node:fs');
const crypto=require('node:crypto');
const SOLVER_SHA256='efd7c0509c3520b167056a376cbf92d7cc85c345f44ecf9cd402e19ea27dcf14';
async function loadCoordinator(path,approved=false){
 if(approved!==true)throw Error('Operator approval of private engine required');
 const bytes=fs.readFileSync(path);
 if(crypto.createHash('sha256').update(bytes).digest('hex')!==SOLVER_SHA256)throw Error('AgentGuard solver digest mismatch');
 const mod=await import('data:text/javascript;base64,'+bytes.toString('base64'));
 if(typeof mod.solveFiniteFeasibility!=='function')throw Error('Missing native coordinator');
 return mod.solveFiniteFeasibility;
}
function routeAndRun({rows,goals,allowedCities,source,policy,solve,workflow}){
 const stop=(decision,reasonCode)=>({decision,reasonCode,published:[],executed:false});
 try{
  if(!Array.isArray(goals)||!goals.length||goals.length>12||!(allowedCities instanceof Set)||typeof source!=='string'||!source||!Array.isArray(rows)||typeof solve!=='function'||!workflow||!policy||!Number.isSafeInteger(policy.maxPasses)||policy.maxPasses<0||policy.maxPasses>24||typeof policy.requireRetry!=='boolean')return stop('REJECT','INVALID_INPUT');
  // The operator, never a model goal, supplies the scope and budget.
  const plans=goals.map(g=>workflow.plan(g,allowedCities));
  if(plans.some((p,i)=>!p||Object.keys(goals[i]).some(k=>!Object.hasOwn(p,k))))return stop('REJECT','GOAL_NOT_AUTHORIZED_OR_SCHEMA_INVALID');
  const choices=plans.map((p,i)=>({agentId:'goal-'+i,options:[
   {id:i+':once',cost:1,policyDecision:policy.requireRetry?'DENY':'ALLOW'},
   {id:i+':retry',cost:2,policyDecision:'ALLOW'},
   {id:i+':unchecked',cost:0,policyDecision:'DENY'}]}));
  const result=solve({choices,exclusions:[],coverageComplete:true,optionsComplete:true,maxStates:10000});
  if(result?.decision!=='ALLOW')return stop('REVIEW','COORDINATION_NOT_PROVEN');
  const selected=result.selectedOptionIds;
  if(!Array.isArray(selected)||selected.length!==plans.length)return stop('REJECT','INVALID_COORDINATOR_OUTPUT');
  let reserved=0;
  for(let i=0;i<selected.length;i++){
   const option=choices[i].options.find(o=>o.id===selected[i]&&o.policyDecision==='ALLOW');
   if(!option)return stop('REJECT','INVALID_COORDINATOR_OUTPUT');reserved+=option.cost;
  }
  if(result.cost!==reserved)return stop('REJECT','INVALID_COORDINATOR_COST');
  if(reserved>policy.maxPasses)return stop('REVIEW','PASS_BUDGET_INSUFFICIENT');
  const published=[],routing=[];
  for(let i=0;i<plans.length;i++){
   const mode=selected[i].endsWith(':retry')?'multi':'single';
   const output=workflow.run(rows,goals[i],allowedCities,source,{mode});
   // Always enforce the publication gate, including for single-pass routing.
   if(!workflow.verify(output.report,rows,plans[i],source))return stop('REJECT','EVIDENCE_NOT_VERIFIED');
   published.push(output.report);routing.push({goalIndex:i,mode});
  }
  return {decision:'ACCEPT',reasonCode:'ALL_GOALS_VERIFIED',reservedPasses:reserved,routing,published,executed:false,scope:'controlled read-only urban workflow; no external actions'};
 }catch{return stop('REJECT','ROUTER_CHECK_FAILED');}
}
module.exports={loadCoordinator,routeAndRun,SOLVER_SHA256};
