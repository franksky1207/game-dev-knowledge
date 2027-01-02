const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
const page=await browser.newPage({viewport:{width:101,height:40},deviceScaleFactor:1});
const result=await page.evaluate(async()=>{
const c=document.createElement('canvas');c.width=c.height=1;
const gl=c.getContext('webgl2',{alpha:false,preserveDrawingBuffer:true});
if(!gl)throw Error('WebGL2 missing');
const compile=(t,src)=>{const s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s};
function program(src){let p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 v=vec2((gl_VertexID << 1) & 2,gl_VertexID & 2);gl_Position=vec4(v*2.-1.,0.,1.);}'));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;out vec4 outColor;'+src));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}
const solid=program('uniform vec4 color;void main(){outColor=color;}');
const sampled=program('uniform sampler2D tex;uniform int premult;void main(){vec4 s=texture(tex,vec2(.5,.5));outColor=premult==1?vec4(s.rgb*s.a,s.a):s;}');
function target(format){
let t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,format,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
let f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('FBO incomplete');
return f;
}
function input(format,pixels){
let t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,format,pixels.length/4,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(pixels));gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
}
function get(){let p=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,p);return [...p]}
function clear(){gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT)}
let out={};
for (const [name,fmt] of [['RGBA8',gl.RGBA8],['SRGB8_ALPHA8',gl.SRGB8_ALPHA8]]){
let f=target(fmt),enc=gl.getFramebufferAttachmentParameter(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.FRAMEBUFFER_ATTACHMENT_COLOR_ENCODING);
out[name]={encoding:enc===gl.SRGB?'sRGB':enc===gl.LINEAR?'linear':enc};
clear();gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.useProgram(solid);gl.uniform4f(gl.getUniformLocation(solid,'color'),1,1,1,.5);
out[name].repeatWhite=[];
for(let i=0;i<4;i++){gl.drawArrays(gl.TRIANGLES,0,3);out[name].repeatWhite.push(get())}
gl.disable(gl.BLEND);
for(const [inName,inputFmt] of [['RGBA8',gl.RGBA8],['SRGB8_ALPHA8',gl.SRGB8_ALPHA8]]){
input(inputFmt,[0,0,0,255,255,255,255,255]);gl.useProgram(sampled);gl.uniform1i(gl.getUniformLocation(sampled,'premult'),0);gl.drawArrays(gl.TRIANGLES,0,3);out[name]['sampleBW_'+inName]=get();
input(inputFmt,[128,128,128,255]);gl.drawArrays(gl.TRIANGLES,0,3);out[name]['sample128_'+inName]=get();
}
if(name==='SRGB8_ALPHA8'){
gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
for (const [title,px,premul] of [['straight_decode_then_multiply',[128,128,128,128],1],['wrong_encoded_multiply_before_decode',[64,64,64,128],0],['linear_multiply_then_encode',[92,92,92,128],0]]){
clear();input(gl.SRGB8_ALPHA8,px);gl.useProgram(sampled);gl.uniform1i(gl.getUniformLocation(sampled,'premult'),premul);gl.drawArrays(gl.TRIANGLES,0,3);out[name][title]=get();
}}
}
// Combine color space + partial transparency + generated mip + PMA.
target(gl.SRGB8_ALPHA8); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
const mipSample=program('uniform sampler2D tex;uniform int multiply;void main(){vec4 s=textureLod(tex,vec2(.5,.5),1.);outColor=multiply==1?vec4(s.rgb*s.a,s.a):s;}');
const decode=x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4);
const encode=x=>x<=.0031308?12.92*x:1.055*Math.pow(x,1/2.4)-.055;
const pixel1=[128,64,0,128],pixel2=[0,128,255,64];
const pm=p=>[...p.slice(0,3).map(v=>Math.round(encode(decode(v/255)*p[3]/255)*255)),p[3]];
const wrong=p=>[...p.slice(0,3).map(v=>Math.round(v*p[3]/255)),p[3]];
out.mipTransparency={};
for (const [key,pix,mult] of [['straight_then_multiply',[...pixel1,...pixel2],1],['linear_pre_multiply',[...pm(pixel1),...pm(pixel2)],0],['encoded_pre_multiply',[...wrong(pixel1),...wrong(pixel2)],0]]){
clear();input(gl.SRGB8_ALPHA8,pix);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.generateMipmap(gl.TEXTURE_2D);gl.useProgram(mipSample);gl.uniform1i(gl.getUniformLocation(mipSample,'multiply'),mult);gl.drawArrays(gl.TRIANGLES,0,3);out.mipTransparency[key]={upload:pix,result:get()};
}
out.mipTransparency.idealRGB=pixel1.slice(0,3).map((v,i)=>Math.round(255*encode((decode(v/255)*pixel1[3]/255+decode(pixel2[i]/255)*pixel2[3]/255)/2)));
const c2=document.createElement('canvas');c2.width=c2.height=1;
const ctx=c2.getContext('2d',{willReadFrequently:true});ctx.fillStyle='black';ctx.fillRect(0,0,1,1);ctx.fillStyle='rgba(255,255,255,.5)';ctx.fillRect(0,0,1,1);
out['canvas2d_default_halfwhite']=[...ctx.getImageData(0,0,1,1).data];
// Compare numeric RGBA data roundtrip through display canvas with direct bytes.
const d=document.createElement('canvas');d.width=5;d.height=1;
const ctxD=d.getContext('2d',{willReadFrequently:true});
const raw=[0,1,5,128,255].map(a=>[123,37,209,a]);
ctxD.putImageData(new ImageData(new Uint8ClampedArray(raw.flat()),5,1),0,0);
const bytes=[...ctxD.getImageData(0,0,5,1).data];
out.canvasDataRoundtrip=raw.map((v,i)=>({input:v,read:bytes.slice(i*4,i*4+4)}));
// Different upload source contracts: ImageData upload uses flag; ImageBitmap stores option.
gl.disable(gl.BLEND);target(gl.RGBA8);gl.useProgram(sampled);gl.uniform1i(gl.getUniformLocation(sampled,'premult'),0);
const src=new ImageData(new Uint8ClampedArray([123,37,209,5]),1,1);
out.imageUpload={};
async function readUpload(name,source,flag){
gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,flag);
gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
if(source instanceof Uint8Array)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,source);
else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,source);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
gl.drawArrays(gl.TRIANGLES,0,3);
out.imageUpload[name]={pixel:get(),error:gl.getError()};gl.deleteTexture(tex);
}
for(const flag of [false,true]){
await readUpload('typed_'+flag,new Uint8Array(src.data),flag);
await readUpload('imageData_'+flag,src,flag);
}
for(const opt of ['none','premultiply']){
const bm=await createImageBitmap(src,{premultiplyAlpha:opt,colorSpaceConversion:'none'});
try{for(const flag of [false,true])await readUpload('imageBitmap_'+opt+'_'+flag,bm,flag)}
finally{bm.close()}
}
out.flagConstraints={};
const arr=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,arr);
for (const flag of [true,false]){
gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,flag);
gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RGBA8,1,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(src.data));
out.flagConstraints['arrayTyped_'+flag]=gl.getError();
}
const pbo=gl.createBuffer();gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER,pbo);gl.bufferData(gl.PIXEL_UNPACK_BUFFER,new Uint8Array(src.data),gl.STATIC_DRAW);
const pboTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,pboTex);
for(const flag of [true,false]){
gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,flag);
gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,0);
out.flagConstraints['pbo_'+flag]=gl.getError();
}
gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER,null);gl.deleteBuffer(pbo);gl.deleteTexture(pboTex);gl.deleteTexture(arr);
return {context:gl.getParameter(gl.VERSION),error:gl.getError(),out};
});
await page.setContent('<style>*{box-sizing:border-box}body{margin:0}.row{width:101px;height:10px}</style><div class="row" style="background:linear-gradient(90deg,black,white)"></div><div class="row" style="background:linear-gradient(90deg in srgb,black,white)"></div><div class="row" style="background:linear-gradient(90deg in srgb-linear,black,white)"></div><div class="row" style="background:linear-gradient(90deg in oklab,black,white)"></div>');
const screenshot=await page.screenshot({path:__dirname+'/gradients.png'});
// Use existing Python Pillow to read PNG; no dependency install.
const midpoints=require('child_process').execFileSync('python',['-c','from PIL import Image; import sys,json; a=Image.open(sys.argv[1]); print(json.dumps([list(a.getpixel((50,y))) for y in (5,15,25,35)]))',__dirname+'/gradients.png'],{encoding:'utf8'});
result.cssGradients={supported:await page.evaluate(()=>['default','srgb','srgb-linear','oklab'].map(v=>v==='default'||CSS.supports('background','linear-gradient(90deg in '+v+',black,white)'))),order:['default','srgb','srgb-linear','oklab'],midpoints:JSON.parse(midpoints)};
fs.writeFileSync(__dirname+'/results.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
