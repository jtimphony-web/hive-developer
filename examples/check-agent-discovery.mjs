// Credential-free bounded discovery experiment. No wallet, payment or model calls.
import assert from 'node:assert/strict';
import {createHiveResearchClient,HIVE_ORIGIN} from './hive-client.mjs';
import {createPublicMcpBridge,PUBLIC_MCP_VERSION} from './hive-public-mcp-stdio.mjs';
const catalog=await createHiveResearchClient().catalog();
const handle=createPublicMcpBridge(),meta={'io.modelcontextprotocol/protocolVersion':PUBLIC_MCP_VERSION,'io.modelcontextprotocol/clientCapabilities':{}};
const tools=await handle({jsonrpc:'2.0',id:'list',method:'tools/list',params:{_meta:meta}});
assert.deepEqual(tools.result.tools.map(t=>t.name),['hive_catalog']);
const refused=await handle({jsonrpc:'2.0',id:'payment-refused',method:'tools/call',params:{_meta:meta,name:'hive_purchase',arguments:{}}});assert(refused.error);
const discovery=await handle({jsonrpc:'2.0',id:'catalog',method:'tools/call',params:{_meta:meta,name:'hive_catalog',arguments:{}}});assert(!discovery.error&&!discovery.result.isError);
const denied=await fetch(HIVE_ORIGIN+'/v4/quotes',{method:'POST',redirect:'error',signal:AbortSignal.timeout(10000),headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:'sandbox',service:'advanced',query:'education',sources:['crossref']})});await denied.body?.cancel();assert.equal(denied.status,401);
assert.equal(catalog.agent_commerce.cryptocurrency_payments,false);
console.log(JSON.stringify({observed_at:new Date().toISOString(),experiment:'bounded_nonmonetary_discovery_and_admission_compatibility',catalog_http_supported:true,mcp_tool_names:tools.result.tools.map(t=>t.name),mcp_real_catalog_call_succeeded:true,unsupported_payment_tool_refused:true,unauthenticated_quote_http:denied.status,x402_payment_enabled:false,x402_bazaar_listing_verified:false,a2a_transport_implemented:false,source_ids:catalog.source_coverage.map(s=>s.id),advanced_price_usd:catalog.services.find(s=>s.id==='advanced').price_usd,provider_financial_posts:0,wallets_created:0,credentials:0,models:0}));
