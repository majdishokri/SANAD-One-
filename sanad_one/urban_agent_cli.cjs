// Operator-supplied scope for local research. Not production authentication.
const fs=require('node:fs'),crypto=require('node:crypto');
const {parseData,run}=require('./multi_agent.cjs');
if(process.argv.length!==5){console.error('Usage: node sanad_one/urban_agent_cli.cjs Train.csv goal.json allowed-cities.json');process.exit(2)}
const bytes=fs.readFileSync(process.argv[2]);
const goal=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const allowed=JSON.parse(fs.readFileSync(process.argv[4],'utf8'));
if(!Array.isArray(allowed)||allowed.some(x=>typeof x!=='string'))throw Error('Invalid operator scope');
const sha=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
console.log(JSON.stringify(run(parseData(bytes.toString('utf8')),goal,new Set(allowed),sha),null,2));
