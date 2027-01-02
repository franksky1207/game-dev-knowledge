import { webcrypto } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const {subtle} = webcrypto;
const te = new TextEncoder();
const td = new TextDecoder('utf-8',{fatal:true});
const pass = 'synthetic test fixture password only';
const profile='synthetic-backup-demo';
const iterations=120000; // fixture only; not production recommendation
const buf = n => webcrypto.getRandomValues(new Uint8Array(n));
const b64 = bytes => Buffer.from(bytes).toString('base64');
const unb64 = (s,size) => {
  if(typeof s!=='string'||s.length>4*Math.ceil(size/3))throw Error('size/encoding');
  const v=Buffer.from(s,'base64');
  if(v.length!==size||b64(v)!==s)throw Error('size/encoding');
  return v;
};
let kdfRuns=0;
async function derive(password,salt,rounds) {
  kdfRuns++;
  const basis=await subtle.importKey('raw',te.encode(password),'PBKDF2',false,['deriveKey']);
  return subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',salt,iterations:rounds},basis,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);
}
async function encrypt(value, revision) {
  const salt=buf(16),iv=buf(12);
  const header=JSON.stringify({profile,revision,kdf:'PBKDF2-SHA256',iterations,salt:b64(salt),iv:b64(iv)});
  const key=await derive(pass,salt,iterations);
  const out=await subtle.encrypt({name:'AES-GCM',iv,tagLength:128,additionalData:te.encode(header)},key,te.encode(JSON.stringify(value)));
  return {header,cipher:b64(new Uint8Array(out))};
}
async function decrypt(packet,password) {
  if(typeof packet.header!=='string'||packet.header.length>512||typeof packet.cipher!=='string'||packet.cipher.length>2048)throw Error('envelope bound');
  const h=JSON.parse(packet.header);
  if(h.profile!==profile||h.kdf!=='PBKDF2-SHA256'||h.iterations!==iterations||!Number.isSafeInteger(h.revision)||h.revision<1)throw Error('unsupported header');
  const salt=unb64(h.salt,16),iv=unb64(h.iv,12);
  const cipher=Buffer.from(packet.cipher,'base64');
  if(cipher.length<16||cipher.length>1024||b64(cipher)!==packet.cipher)throw Error('cipher bound');
  const key=await derive(password,salt,iterations);
  const plain=await subtle.decrypt({name:'AES-GCM',iv,tagLength:128,additionalData:te.encode(packet.header)},key,cipher);
  const obj=JSON.parse(td.decode(plain));
  if(typeof obj!=='object'||!Number.isSafeInteger(obj.revision)||obj.revision!==h.revision||!Number.isInteger(obj.balance))throw Error('domain check');
  return obj;
}
async function fails(f){try{await f();return false;}catch{return true;}}
const a=await encrypt({revision:1,balance:5},1), b=await encrypt({revision:1,balance:5},1);
assert.notEqual(a.cipher,b.cipher);
assert.notEqual(JSON.parse(a.header).salt,JSON.parse(b.header).salt);
assert.notEqual(JSON.parse(a.header).iv,JSON.parse(b.header).iv);
assert.deepEqual(await decrypt(a,pass),{revision:1,balance:5});
const h=JSON.parse(a.header), changedHeader=JSON.stringify({...h,revision:2});
const flipped=Buffer.from(a.cipher,'base64');flipped[0]^=1;
const cases={
 wrongPassword:await fails(()=>decrypt(a,'wrong sample')),
 modifiedCipher:await fails(()=>decrypt({...a,cipher:b64(flipped)},pass)),
 modifiedSupportedRevisionAAD:await fails(()=>decrypt({...a,header:changedHeader},pass)),
 changedHeaderWhitespaceAAD:await fails(()=>decrypt({...a,header:JSON.stringify(h,null,1)},pass)),
 headerCipherFromDifferentExport:await fails(()=>decrypt({header:a.header,cipher:b.cipher},pass))
};
const before=kdfRuns;
cases.excessiveKdfRejectedBeforeWork=await fails(()=>decrypt({...a,header:JSON.stringify({...h,iterations:999999999})},pass))&&kdfRuns===before;
const malformed=await encrypt({revision:1,balance:2.5},1);
cases.validAuthInvalidBusinessRejected=await fails(()=>decrypt(malformed,pass));
assert(Object.values(cases).every(Boolean));
const active={revision:2,balance:9};
// Correct-old-auth is not authorization to overwrite newer state.
const older=await decrypt(a,pass);
const staleRequiresExplicitRestore=older.revision<active.revision;
assert(staleRequiresExplicitRestore);
const result={node:process.version,ciphertextVaries:true,saltAndIvDiffer:true,validRestore:true,rejected:cases,
  validOldBackupStillRequiresPolicy:staleRequiresExplicitRestore};
writeFileSync(process.argv[2]??new URL('./results.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));
