import http from 'node:http';import fs from 'node:fs';import assert from 'node:assert/strict';
import {initial,stage,commit} from './core.mjs';
const data=initial(),history=[];
const server=http.createServer(async(req,res)=>{
 const reply=(status,obj)=>{res.writeHead(status,{'Content-Type':'application/json','ETag':'"rev-'+data.revision+'"','Cache-Control':'no-store'});res.end(JSON.stringify(obj));}
 if(req.method==='GET')return reply(200,data);
 if(req.method!=='PATCH')return reply(405,{error:'method'});
 const chunks=[];for await(const chunk of req)chunks.push(chunk);
 let json;try{json=JSON.parse(Buffer.concat(chunks))}catch{return reply(400,{error:'json'})}
 if(req.headers['if-match']!=='"rev-'+data.revision+'"')return reply(412,{error:'stale'});
 const s=stage(data,json,data.revision);
 if(s.status!=='ready')return reply(422,{error:s.status});
 // All mutation is synchronous in this fixture; production use one durable transaction.
 if(commit(data,s)!=='committed')return reply(412,{error:'stale'});
 history.push({revision:data.revision,patch:json});reply(200,data);
});
try{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port;
 const get=async()=>{const r=await fetch(url);return {etag:r.headers.get('etag'),body:await r.json()}};
 const patch=async(etag,body)=>{const r=await fetch(url,{method:'PATCH',headers:{'If-Match':etag,'Content-Type':'application/json-patch+json'},body:JSON.stringify(body)});return {status:r.status,etag:r.headers.get('etag'),body:await r.json()}};
 const base=await get(),p=[{op:'replace',path:'/rows/0/score',value:60},{op:'test',path:'/rows/1/id',value:'NO'}];
 const bad=await patch(base.etag,p);assert.equal(bad.status,422);assert.deepEqual(await get(),base);assert.equal(history.length,0);
 const a=[{op:'test',path:'/rows/0/id',value:'a'},{op:'replace',path:'/rows/0/score',value:61}],b=[{op:'test',path:'/rows/1/id',value:'b'},{op:'replace',path:'/rows/1/score',value:71}];
 const simultaneous=await Promise.all([patch(base.etag,a),patch(base.etag,b)]);
 assert.deepEqual(simultaneous.map(r=>r.status).sort(),[200,412]);assert.equal(history.length,1);
 const updated=await get();const retry=await patch(updated.etag,simultaneous[0].status===412?a:b);assert.equal(retry.status,200);assert.equal(history.length,2);
 assert.equal(retry.body.rows[0].score,61);assert.equal(retry.body.rows[1].score,71);
 fs.writeFileSync(process.argv[2]??'http-results.json',JSON.stringify({scope:'actual local HTTP server requests using original in-memory fixture, no durable DB or production authentication; atomicity synchronous event-loop fixture only',failedPatch:{status:bad.status,unchanged:true},concurrentStatus:simultaneous.map(r=>r.status),retryStatus:retry.status,final:retry.body,receipts:history},null,2)+'\n');
 console.log({failed:bad.status,concurrent:simultaneous.map(r=>r.status),retry:retry.status,history:history.length});
}finally{server.close();}
