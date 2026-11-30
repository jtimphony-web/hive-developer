// SPDX-License-Identifier: MIT
// Copyright (c) 2026 James Timphony
// Synthetic HTTP fixtures only: no real key, account, payment or network call.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createHiveResearchClient,HIVE_ORIGIN} from '../examples/hive-client.mjs';
import {createPublicMcpBridge,PUBLIC_MCP_VERSION} from '../examples/hive-public-mcp-stdio.mjs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const key='hvk4_'+'a'.repeat(64);
function fixture({mode='sandbox',price=10,approved=true,live=true,role='agent'}={}){
 const calls=[];
 const fetcher=async(url,options)=>{
  assert.equal(new URL(url).origin,HIVE_ORIGIN);assert.equal(options.redirect,'manual');assert.ok(options.signal);
  const path=new URL(url).pathname,body=options.body?JSON.parse(options.body):null;calls.push({path,body,authenticated:!!options.headers.Authorization});
  if(path==='/v4/catalog')return Response.json({billing_mode:mode==='live'?'live':'test',live_billing_enabled:live,services:[{id:'advanced',price_units:price,qualified:live}],commercial_onboarding:{enabled:live,qualified_services:live?[{id:'advanced',price_units:price}]:[]}});
  assert.equal(options.headers.Authorization,'Bearer '+key);
  if(path==='/v4/account')return Response.json({role,status:'active',commercial_access_approved:approved,wallets:[{mode}]});
  if(path==='/v4/quotes')return Response.json({quote_id:'synthetic_quote',mode,price_units:price,maximum_charge_units:price,funded:true});
  if(path==='/v4/research')return Response.json({request_id:'synthetic_request',mode,settlement:'settled',charged_units:price});
  throw Error('UNEXPECTED_SYNTHETIC_PATH');
 };
 return {calls,client:createHiveResearchClient({key,mode,maxUnits:10,fetcher})};
}
test('public discovery omits credentials and creates no work',async()=>{
 const f=fixture();await f.client.catalog();assert.deepEqual(f.calls,[{path:'/v4/catalog',body:null,authenticated:false}]);
});
test('quote and deliberate execution stay separate with exact price and stable replay payload',async()=>{
 const f=fixture(),plan=await f.client.prepare();assert.equal(plan.quote.price_units,10);assert.ok(!f.calls.some(c=>c.path==='/v4/research'));assert.ok(!JSON.stringify(plan).includes(key));
 await assert.rejects(f.client.execute(plan,{authorizeUnits:9}),/EXACT_PRICE_AUTHORIZATION_REQUIRED/);await f.client.execute(plan,{authorizeUnits:10});await f.client.execute(plan,{authorizeUnits:10});
 const executions=f.calls.filter(c=>c.path==='/v4/research');assert.equal(executions.length,2);assert.deepEqual(executions[0].body,executions[1].body);assert.equal(executions[0].body.max_units,10);
});
test('LIVE access requires actual invitation and qualified availability',async()=>{
 for(const options of [{mode:'live',approved:false},{mode:'live',live:false},{role:'owner'},{price:11}]){
  const f=fixture(options);await assert.rejects(f.client.prepare());assert.ok(!f.calls.some(c=>c.path==='/v4/quotes'||c.path==='/v4/research'));
 }
});
test('altered saved mode/ceiling fails before sending research',async()=>{
 const f=fixture(),plan=await f.client.prepare();for(const change of [p=>p.mode='live',p=>p.execution.max_units=11,p=>p.agent_key_sha256='altered']){const p=structuredClone(plan);change(p);await assert.rejects(f.client.execute(p,{authorizeUnits:10}),/SAVED_PLAN_REFUSED/);}assert.ok(!f.calls.some(c=>c.path==='/v4/research'));
});
test('uncertain transport has one attempt and preserves the supplied plan',async()=>{
 const f=fixture(),plan=await f.client.prepare(),before=JSON.stringify(plan);let calls=0;
 const client=createHiveResearchClient({key,fetcher:async(url)=>{if(url.endsWith('/v4/account'))return Response.json({role:'agent',status:'active',wallets:[{mode:'sandbox'}]});calls++;throw Error('PRIVATE_RAW_MESSAGE');}});
 await assert.rejects(client.execute(plan,{authorizeUnits:10}),e=>e.code==='TRANSPORT_UNCONFIRMED_PRESERVE_PLAN'&&!e.message.includes('PRIVATE'));assert.equal(calls,1);assert.equal(JSON.stringify(plan),before);
});
test('redirects and arbitrary provider error content are refused without following',async()=>{
 let calls=0;const c=createHiveResearchClient({fetcher:async()=>{calls++;return new Response(null,{status:302,headers:{Location:'https://unrelated.invalid'}});}});await assert.rejects(c.catalog(),/REDIRECT_REFUSED/);assert.equal(calls,1);
 await assert.rejects(createHiveResearchClient({fetcher:async()=>Response.json({error:{code:'SOURCE_UNAVAILABLE',message:'PRIVATE_RAW_MESSAGE'}},{status:503})}).catalog(),e=>e.code==='SOURCE_UNAVAILABLE'&&!e.message.includes('PRIVATE'));
});
test('one AI tool exposes only public catalog metadata and refuses work or credentials',async()=>{
 let calls=0;const handle=createPublicMcpBridge({fetcher:async(url,options)=>{
  calls++;assert.equal(url,HIVE_ORIGIN+'/v4/mcp');assert.equal(options.redirect,'manual');assert.equal(options.headers.Authorization,undefined);const request=JSON.parse(options.body);assert.equal(request.params.name,'hive_catalog');
  return Response.json({jsonrpc:'2.0',id:request.id,result:{resultType:'complete',structuredContent:{version:'4.0',billing_mode:'test',live_billing_enabled:false,services:[{id:'advanced',price_units:10,qualified:false}],source_coverage:[{id:'crossref',domain:'academic',records:null,cache_status:'unknown'}],merchant_disclosure:{private_marker:'DO_NOT_FORWARD_PRIVATE'}}}});
 }}),meta={'io.modelcontextprotocol/protocolVersion':PUBLIC_MCP_VERSION,'io.modelcontextprotocol/clientCapabilities':{}};
 const listing=await handle({jsonrpc:'2.0',id:'tools',method:'tools/list',params:{_meta:meta}});assert.deepEqual(listing.result.tools.map(t=>t.name),['hive_catalog']);
 const refused=await handle({jsonrpc:'2.0',id:'refused',method:'tools/call',params:{_meta:meta,name:'hive_quote',arguments:{}}});assert.ok(refused.error);assert.equal(calls,0);
 const catalog=await handle({jsonrpc:'2.0',id:'catalog',method:'tools/call',params:{_meta:meta,name:'hive_catalog',arguments:{}}});assert.equal(calls,1);assert.equal(catalog.result.structuredContent.source_coverage[0].records,null);assert.ok(!JSON.stringify(catalog).includes('DO_NOT_FORWARD_PRIVATE'));
});
test('standalone stdio example starts and lists its one tool without network or credential environment',()=>{
 const input=[{jsonrpc:'2.0',id:'initialize',method:'initialize',params:{protocolVersion:'2025-11-25',capabilities:{},clientInfo:{name:'Synthetic offline check',version:'1'}}},{jsonrpc:'2.0',method:'notifications/initialized'},{jsonrpc:'2.0',id:'list',method:'tools/list',params:{}}].map(JSON.stringify).join('\n')+'\n';
 const r=spawnSync(process.execPath,[fileURLToPath(new URL('../examples/hive-public-mcp-stdio.mjs',import.meta.url))],{input,encoding:'utf8',timeout:5000,maxBuffer:262144,env:{PATH:process.env.PATH,SystemRoot:process.env.SystemRoot}});assert.equal(r.status,0);assert.equal(r.stderr,'');const lines=r.stdout.trim().split('\n').map(JSON.parse);assert.equal(lines.length,2);assert.deepEqual(lines[1].result.tools.map(t=>t.name),['hive_catalog']);
});
