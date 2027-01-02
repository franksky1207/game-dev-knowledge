const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
const page=await browser.newPage({viewport:{width:101,height:40},deviceScaleFactor:1});
const result=await page.evaluate(()=>{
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
const c2=document.createElement('canvas');c2.width=c2.height=1;
const ctx=c2.getContext('2d',{willReadFrequently:true});ctx.fillStyle='black';ctx.fillRect(0,0,1,1);ctx.fillStyle='rgba(255,255,255,.5)';ctx.fillRect(0,0,1,1);
out['canvas2d_default_halfwhite']=[...ctx.getImageData(0,0,1,1).data];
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
