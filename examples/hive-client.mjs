// SPDX-License-Identifier: MIT
// Copyright (c) 2026 James Timphony
// Node20+, dependency-free. Public catalog by default. Never buys credits.
import {randomUUID,createHash} from 'node:crypto';
import {open} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
export const HIVE_ORIGIN='https://hive.jtimphony.workers.dev';
const cap=262144,plain=x=>!!x&&typeof x==='object'&&!Array.isArray(x),units=x=>Number.isSafeInteger(x)&&x>0&&x<=100;
const identifier=x=>typeof x==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(x),fingerprint=k=>createHash('sha256').update(k).digest('hex');
const fail=code=>{const e=new Error(code);e.code=code;throw e;};
export function createHiveResearchClient({key='',mode='sandbox',maxUnits=10,fetcher=fetch}={}){
 if(!['sandbox','test','live'].includes(mode)||!units(maxUnits))fail('MODE_OR_MAXIMUM_INVALID');
 const agent=()=>{if(!/^hvk4_[a-f0-9]{64}$/.test(key))fail('SCOPED_AGENT_KEY_REQUIRED');};
 async function call(path,body,auth=false){
  if(auth)agent();let r;try{r=await fetcher(HIVE_ORIGIN+path,{method:body===undefined?'GET':'POST',redirect:'manual',signal:AbortSignal.timeout(15000),headers:{Accept:'application/json',...(auth?{Authorization:'Bearer '+key}:{}),...(body===undefined?{}:{'Content-Type':'application/json'})},...(body===undefined?{}:{body:JSON.stringify(body)})});}catch{fail('TRANSPORT_UNCONFIRMED_PRESERVE_PLAN');}
  if(r.status>=300&&r.status<400){await r.body?.cancel();fail('REDIRECT_REFUSED');}
  if(!/^application\/json(?:\s*;|$)/i.test(r.headers.get('content-type')||'')){await r.body?.cancel();fail('RESPONSE_TYPE_REFUSED');}
  const reader=r.body?.getReader();if(!reader)fail('RESPONSE_BODY_REQUIRED');let n=0;const chunks=[];
  try{for(;;){const x=await reader.read();if(x.done)break;n+=x.value.byteLength;if(n>cap){await reader.cancel();fail('RESPONSE_LIMIT');}chunks.push(x.value);}}finally{reader.releaseLock();}
  let data;try{data=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks)));}catch{fail('RESPONSE_SCHEMA_REFUSED');}if(!plain(data))fail('RESPONSE_SCHEMA_REFUSED');
  if(!r.ok)fail(/^[A-Z][A-Z0-9_]{0,79}$/.test(data.error?.code||'')?data.error.code:'REQUEST_REFUSED_PRESERVE_PLAN');return data;
 }
 async function scope(active=true){const a=await call('/v4/account',undefined,true);if(a.role!=='agent'||!Array.isArray(a.wallets)||a.wallets.length!==1||a.wallets[0].mode!==mode||active&&a.status!=='active')fail('AGENT_WALLET_SCOPE_REQUIRED');if(active&&mode==='live'&&a.commercial_access_approved!==true)fail('LIVE_INVITATION_REQUIRED');}
 function validate(p){const q=p?.quote,e=p?.execution;
  if(!plain(p)||p.schema_version!=='hive-research-plan-1'||p.origin!==HIVE_ORIGIN||p.mode!==mode||p.agent_key_sha256!==fingerprint(key)||p.authorized_ceiling_units!==maxUnits||!plain(q)||q.mode!==mode||!units(q.price_units)||q.price_units>maxUnits||q.maximum_charge_units!==q.price_units||q.funded!==true||!identifier(q.quote_id)||!plain(e)||Object.keys(e).sort().join(',')!=='idempotency_key,max_units,quote_id'||e.quote_id!==q.quote_id||e.max_units!==q.price_units||typeof e.idempotency_key!=='string'||!/^[A-Za-z0-9_-]{8,80}$/.test(e.idempotency_key))fail('SAVED_PLAN_REFUSED');
 }
 return {
  catalog:()=>call('/v4/catalog'),
  async prepare(input={service:'advanced',operation:'search',domains:['academic'],sources:['crossref'],query:'education',limit:3}){
   agent();if(!plain(input)||Object.hasOwn(input,'mode')||!['basic','advanced','verified','analysis'].includes(input.service))fail('RESEARCH_INPUT_REFUSED');
   await scope();const c=await call('/v4/catalog'),s=c.services?.find(s=>s.id===input.service);
   if(!units(s?.price_units)||s.price_units>maxUnits)fail('PRICE_EXCEEDS_AUTHORIZED_CEILING');
   if(mode==='live'&&(c.billing_mode!=='live'||c.live_billing_enabled!==true||c.commercial_onboarding?.enabled!==true||s.qualified!==true||!c.commercial_onboarding?.qualified_services?.some(x=>x.id===input.service&&x.price_units===s.price_units)))fail('LIVE_SERVICE_UNAVAILABLE');
   const quote=await call('/v4/quotes',{...input,mode},true);if(quote.price_units!==s.price_units)fail('PRICE_CHANGED_REVIEW_NEW_QUOTE');
   const p={schema_version:'hive-research-plan-1',origin:HIVE_ORIGIN,mode,agent_key_sha256:fingerprint(key),authorized_ceiling_units:maxUnits,quote,execution:{quote_id:quote.quote_id,max_units:quote.price_units,idempotency_key:randomUUID()}};validate(p);return p;
  },
  async execute(plan,{authorizeUnits}={}){
   agent();validate(plan);if(authorizeUnits!==plan.execution.max_units)fail('EXACT_PRICE_AUTHORIZATION_REQUIRED');await scope();
   const r=await call('/v4/research',plan.execution,true);
   if(r.mode!==mode||!identifier(r.request_id)||!Number.isSafeInteger(r.charged_units)||r.charged_units<0||r.charged_units>plan.execution.max_units||!((r.settlement==='settled'||r.state==='settled')?r.charged_units===plan.quote.price_units:r.state==='reserved'&&r.charged_units===0))fail('SETTLEMENT_UNCONFIRMED_PRESERVE_PLAN');return r;
  },
  async status(id){agent();if(!identifier(id))fail('REQUEST_IDENTIFIER_REFUSED');await scope(false);return call('/v4/requests/'+id,undefined,true);}
 };
}
async function main(){
 const [action,mode,file,maximum,...extra]=process.argv.slice(2);if(extra.length)fail('UNSUPPORTED_ACTION');
 if(action===undefined){const c=await createHiveResearchClient().catalog();console.log(JSON.stringify({billing_mode:c.billing_mode,live_billing_enabled:c.live_billing_enabled,services:c.services,source_coverage:c.source_coverage,commercial_onboarding:c.commercial_onboarding},null,2));return;}
 if(!['--quote','--execute'].includes(action)||!mode||!file||!/^[1-9][0-9]{0,2}$/.test(maximum||''))fail('USE_QUOTE_OR_EXECUTE_WITH_MODE_FILE_MAXIMUM');
 const c=createHiveResearchClient({key:process.env.HIVE_API_KEY||'',mode,maxUnits:Number(maximum)});
 if(action==='--quote'){const p=await c.prepare(),h=await open(file,'wx',0o600);try{await h.writeFile(JSON.stringify(p,null,2)+'\n');await h.sync();}finally{await h.close();}console.log(JSON.stringify({saved:true,mode,quoted_units:p.quote.price_units,separate_execution_required:true}));return;}
 const h=await open(file,'r');let p;try{const b=Buffer.alloc(cap+1),{bytesRead}=await h.read(b,0,cap+1,0);if(bytesRead>cap)fail('PLAN_FILE_LIMIT');p=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b.subarray(0,bytesRead)));}finally{await h.close();}
 console.log(JSON.stringify(await c.execute(p,{authorizeUnits:p?.execution?.max_units}),null,2));
}
if(process.argv[1]&&import.meta.url===pathToFileURL(resolve(process.argv[1])).href)main().catch(e=>{console.error(/^[A-Z][A-Z0-9_]{0,79}$/.test(e?.code||'')?e.code:'EXAMPLE_FAILED_PRESERVE_PLAN');process.exitCode=1;});
