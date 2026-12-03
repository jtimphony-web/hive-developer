import {readFile,writeFile} from 'node:fs/promises';
const base=JSON.parse(await readFile(new URL('./HIVE-Research-API.postman_collection.json',import.meta.url),'utf8'));
const docs=await readFile(new URL('./README.md',import.meta.url),'utf8');
const collection=structuredClone(base);collection.info={...collection.info,name:'HIVE AI Agent Quickstart',description:docs};delete collection.info._postman_id;
const specs=[
 ['academic','Scientific bibliography',{service:'advanced',operation:'search',query:'education',domains:['academic'],sources:['crossref'],limit:3}],
 ['economic','Economic intelligence',{service:'advanced',operation:'search',query:'GDP',domains:['economic'],sources:['world-bank'],filters:{country:'USA',indicator:'NY.GDP.MKTP.KD.ZG'},limit:3}],
 ['corporate','Corporate filings',{service:'advanced',operation:'search',query:'NVIDIA',domains:['corporate'],sources:['sec-edgar'],filters:{form:'10-K'},limit:3}],
 ['grants','Grants and funding',{service:'advanced',operation:'search',query:'research',domains:['grants'],sources:['grants-gov'],limit:3}],
 ['regulatory','Regulatory intelligence',{service:'advanced',operation:'search',query:'notice',domains:['regulatory'],sources:['federal-register'],limit:3}],
 ['changes','Scientific change detection',{service:'advanced',operation:'changes',query:'education',domains:['academic'],sources:['crossref'],filters:{from:'{{watch_since}}'},limit:3}]
];
collection.event[0].script.exec=collection.event[0].script.exec.map(line=>line.replace("if(allowed[address.pathname]!==pm.request.method)","if(allowed[address.pathname]!==pm.request.method&&!(pm.request.method==='GET'&&/^\\/v4\\/requests\\/[A-Za-z0-9_-]{1,80}$/.test(address.pathname)))"));
collection.event[0].script.exec.unshift("if(!pm.variables.get('watch_since'))pm.variables.set('watch_since','2026-12-01');");
collection.item=[{...collection.item[0],name:'Public discovery — no key needed'},...specs.map(([id,name,input])=>{
 const folder=structuredClone(base.item[1]);folder.name=name;folder.description='Authorize at most 10 sandbox units for one folder iteration. Quote, execute, then verify status. No purchases, scheduler or automatic retries. '+(id==='changes'?'Set local watch_since (YYYY-MM-DD) to your actual reference date.':'');
 for(const item of folder.item){item.name=item.name.replace('Academic bibliography',name);let raw=JSON.stringify(item);raw=raw.replaceAll('academic_',id+'_');Object.assign(item,JSON.parse(raw));}
 folder.item[0].request.body.raw=JSON.stringify({mode:'sandbox',...input},null,2);
 folder.item[1].event[0].script.exec.push("pm.variables.set('"+id+"_request_id',data.request_id);");
 folder.item.push({name:'3. Verify '+name+' request status',request:{method:'GET',auth:{type:'bearer',bearer:[{key:'token',value:'{{vault:hive_sandbox_key}}',type:'string'}]},header:[],url:{raw:'{{base_url}}/v4/requests/{{'+id+'_request_id}}',host:['{{base_url}}'],path:['v4','requests','{{'+id+'_request_id}}']},description:'Read only this scoped sandbox request. Compare the returned ID and charge; a transport failure must not cause an automatic new execution.'},event:[{listen:'test',script:{type:'text/javascript',exec:["pm.test('Status HTTP 200',()=>pm.response.to.have.status(200));","const data=pm.response.json();","pm.test('Same sandbox request and bounded charge',()=>{pm.expect(data.request_id).to.equal(pm.variables.get('"+id+"_request_id'));pm.expect(data.mode).to.equal('sandbox');pm.expect(data.charged_units).to.be.at.most(10);});"]}}]});
 return folder;
})];
const text=JSON.stringify(collection,null,2)+'\n';
if(/hvo4_[a-f0-9]{64}|hvk4_[a-f0-9]{64}|hvr4_[a-f0-9]{64}|sk_live_|sk_test_|whsec_|\/admin\/|\/v1\/|\/v4\/(?:accounts?|keys|checkout|payments|refunds|monitors|limits)/i.test(text))throw Error('PUBLIC_COLLECTION_AUDIT_FAILED');
await writeFile(new URL('./HIVE-AI-Agent-Quickstart.postman_collection.json',import.meta.url),text);
console.log(JSON.stringify({collection:collection.info.name,folders:collection.item.length,requests:collection.item.flatMap(f=>f.item).length,secrets:0,shared_variables:collection.variable.map(v=>v.key)}));
