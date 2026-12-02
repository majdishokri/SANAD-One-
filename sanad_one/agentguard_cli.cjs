// Operator-only entrypoint; paths and policy must not originate from model output.
const fs=require('node:fs'),crypto=require('node:crypto');
const workflow=require('./multi_agent.cjs');
const {loadCoordinator,routeAndRun}=require('./agentguard_router.cjs');
async function main(){
 const [solver,csv,goalsFile,scopeFile,policyFile,approval]=process.argv.slice(2);
 if(!solver||!csv||!goalsFile||!scopeFile||!policyFile||approval!=='--approve-private-engine')throw Error('Usage: node sanad_one/agentguard_cli.cjs SOLVER TRAIN_CSV GOALS_JSON SCOPE_JSON POLICY_JSON --approve-private-engine');
 const solve=await loadCoordinator(solver,true),bytes=fs.readFileSync(csv);
 const scope=JSON.parse(fs.readFileSync(scopeFile,'utf8'));
 if(!Array.isArray(scope)||scope.some(c=>typeof c!=='string'))throw Error('Invalid operator scope');
 const result=routeAndRun({rows:workflow.parseData(bytes.toString('utf8')),goals:JSON.parse(fs.readFileSync(goalsFile,'utf8')),allowedCities:new Set(scope),source:crypto.createHash('sha256').update(bytes).digest('hex'),policy:JSON.parse(fs.readFileSync(policyFile,'utf8')),solve,workflow});
 console.log(JSON.stringify(result,null,2));if(result.decision!=='ACCEPT')process.exitCode=1;
}
main().catch(()=>{console.error('Router input or engine validation failed');process.exitCode=1});
