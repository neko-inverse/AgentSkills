// Local numerical scoring only. No API client, traffic, keys, prompts or updates.
import {readFileSync} from 'node:fs'
import {decodeDetector} from './detector-codec.mjs'
import {analyzeSharedOutputs,supportsSharedDetector} from './shared-detector.mjs'
import {analyzeGlobalOutputs} from './modeltrace.mjs'

const data = name => readFileSync(new URL(name,import.meta.url))
const weights=decodeDetector(data('shared_detector.bin'))
const dub=JSON.parse(data('dubias.json'))
const trace=JSON.parse(data('modeltrace.json'))
if(!supportsSharedDetector(dub,weights) || trace.models.length!==23) throw Error('reference mismatch')
const names=trace.models.map(m=>m.id)
const input=JSON.parse(readFileSync(0,'utf8'))
function run({rows,strict=false,verify=false}) {
  const args=rows.map(({numbers,n,text})=>({expected_count:n,text:verify?text:numbers.join(' ')}))
  const d=analyzeSharedOutputs(args,dub,weights,{allowPartial:!strict})
  const result={state:d.decision??'scored',top:d.prediction || '',rank:d.results.map(x=>x.model),
    p:d.probability,second:d.results[1]?.probability??null,replay:!!d.replay,
    trace:null,labels:names}
  if(verify) result.scores=d.results.map(x=>x.score)
  if(!verify && rows.length===3 && d.used_outputs===3 && result.top && !result.replay) {
    result.single=args.map(arg=>analyzeSharedOutputs([arg],dub,weights,{allowPartial:true}).prediction||'')
    result.omit=args.map((_,i)=>analyzeSharedOutputs(args.filter((_,j)=>j!==i),dub,weights,{allowPartial:true}).prediction||'')
    const t=analyzeGlobalOutputs(args,trace)
    result.trace={top:t.prediction,accepted:t.accepted_model||null,decision:t.decision,
      unknown:t.unknown_probability}
  }
  return result
}
process.stdout.write(JSON.stringify(input.map(run)))
