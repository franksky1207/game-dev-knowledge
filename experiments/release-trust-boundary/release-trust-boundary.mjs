import {createHash, generateKeyPairSync, sign, verify} from 'node:crypto';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
// Isolated generated test keys only. This is an educational policy fixture, not TUF or a real signing protocol.
const h=b=>createHash('sha256').update(b).digest('hex');
const pair=generateKeyPairSync('ed25519'), stranger=generateKeyPairSync('ed25519');
const bytes=m=>Buffer.from(JSON.stringify(m)); // Fixed fixture serialization, NOT a general canonicalization standard.
const signed=(m,key=pair.privateKey)=>({m,signature:sign(null,bytes(m),key)});
const v1=signed({version:1,expires:1300,resources:{'app.js':h('old app'),'atlas.bin':h('old atlas')}});
const v2=signed({version:2,expires:1400,resources:{'app.js':h('new app'),'atlas.bin':h('new atlas')}});
const expired=signed({version:3,expires:1050,resources:v2.m.resources});
const replaced=signed({version:3,expires:1500,resources:{'app.js':h('unexpected app'),'atlas.bin':h('new atlas')}},stranger.privateKey);
const sameVersionDifferent=signed({...v2.m,resources:{...v2.m.resources,'atlas.bin':h('old atlas')}});
const actualV2={'app.js':'new app','atlas.bin':'new atlas'};
const checkHash=(env,resources)=>Object.keys(env.m.resources).every(key=>typeof resources[key]==='string'&&h(resources[key])===env.m.resources[key]);
function check(env,resources,highWater,trustedHash,now){
 if(!verify(null,bytes(env.m),pair.publicKey,env.signature))return 'reject-untrusted-signature';
 if(env.m.version<highWater)return 'reject-rollback';
 if(env.m.version===highWater&&h(bytes(env.m))!==trustedHash)return 'reject-version-equivocation';
 if(env.m.expires<=now)return 'reject-expired-metadata';
 if(!checkHash(env,resources))return 'reject-content-mismatch';
 return 'accept-update';
}
const cases=[
 ['valid-current',v2,actualV2],
 ['corrupt-byte',v2,{'app.js':'NEW app','atlas.bin':'new atlas'}],
 ['replaced-manifest-and-content',replaced,{'app.js':'unexpected app','atlas.bin':'new atlas'}],
 ['validly-signed-old-version',v1,{'app.js':'old app','atlas.bin':'old atlas'}],
 ['validly-signed-expired',expired,actualV2],
 ['mix-and-match-same-version',sameVersionDifferent,{'app.js':'new app','atlas.bin':'old atlas'}],
 ['validly-signed-manifest-wrong-artifact',v2,{'app.js':'new app','atlas.bin':'old atlas'}],
];
const rows=cases.map(([id,env,res])=>({id,hashOnly:checkHash(env,res),signedFreshnessCheck:check(env,res,2,h(bytes(v2.m)),1100)}));
assert.equal(rows.filter(r=>r.signedFreshnessCheck==='accept-update').length,1);
assert.equal(rows.filter(r=>r.hashOnly).length,5);
const outputs={environment:process.version,scope:'Synthetic local ephemeral Ed25519 keys, fixed fixture JSON serialization. No network, no real updater.',rows};
writeFileSync(process.argv[2]||'release-trust-boundary.results.json',JSON.stringify(outputs,null,2)+'\n');console.table(rows);
