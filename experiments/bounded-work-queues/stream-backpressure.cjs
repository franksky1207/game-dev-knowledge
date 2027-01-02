// Native WHATWG WritableStream in Node, explicit backpressure and payload accounting. No external I/O.
const assert=require('node:assert/strict');
const deferred=()=>{let resolve;const promise=new Promise(r=>resolve=r);return{promise,resolve}};
async function scenario(eager){
 const N=20,bytes=65536,gate=deferred(),firstWrite=deferred(),atCapacity=deferred();let produced=0,done=0;
 const stream=new WritableStream({async write(chunk){firstWrite.resolve();await gate.promise;assert.equal(chunk.byteLength,bytes);done++;}}, {highWaterMark:4,size:()=>1});
 const writer=stream.getWriter(),writes=[];
 const make=()=>{produced++;if(produced===(eager?20:4))atCapacity.resolve();return new Uint8Array(bytes)};
 let produce;
 if(eager){for(let i=0;i<N;i++)writes.push(writer.write(make()));produce=Promise.resolve()}
 else{produce=(async()=>{for(let i=0;i<N;i++){await writer.ready;writes.push(writer.write(make()));}})()}
 await atCapacity.promise;await firstWrite.promise;
 const stalled={produced,done,desiredSize:writer.desiredSize,payloadBytes:(produced-done)*bytes};
 assert.equal(produced,eager?20:4);assert.equal(writer.desiredSize,eager?-16:0);
 gate.resolve();await produce;await Promise.all(writes);await writer.close();
 assert.equal(done,N);return{eager,stalled,drained:{produced,done}};
}
(async()=>{console.log(JSON.stringify({node:process.version,embedded_writablestream_sha256:require('node:crypto').createHash('sha256').update(process.binding('natives')['internal/webstreams/writablestream']).digest('hex'),await_ready:await scenario(false),eager:await scenario(true)},null,2))})().catch(e=>{console.error(e);process.exit(1)});
