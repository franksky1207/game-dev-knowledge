const fs=require('fs');
const { chromium }=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
const page=await browser.newPage();
const result=await page.evaluate(()=>{
const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
const gl=canvas.getContext('webgl',{alpha:false,preserveDrawingBuffer:true});
if(!gl)throw Error('no WebGL');
function shader(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));return s;}
const p=gl.createProgram();
gl.attachShader(p,shader(gl.VERTEX_SHADER,'attribute vec2 pos;void main(){gl_Position=vec4(pos,0.,1.);}'));
gl.attachShader(p,shader(gl.FRAGMENT_SHADER,'precision highp float;uniform sampler2D tex;uniform vec2 xy;void main(){gl_FragColor=texture2D(tex,xy);}'));
gl.linkProgram(p); if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));gl.useProgram(p);
const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const pos=gl.getAttribLocation(p,'pos');gl.vertexAttribPointer(pos,2,gl.FLOAT,false,0,0);gl.enableVertexAttribArray(pos);
const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
const read=()=>{let d=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,d);return [...d]};
function sample(pixels,mode,xy,w=pixels.length/4,bg=[1,1,1]){gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(pixels));gl.enable(gl.BLEND);gl.blendFunc(mode==='premult'?gl.ONE:gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.clearColor(...bg,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform2fv(gl.getUniformLocation(p,'xy'),xy);gl.drawArrays(gl.TRIANGLES,0,3);return read();}
let data={};
for(const [name,pixels,mode] of [
 ['straight_transparent_black',[255,0,0,255,0,0,0,0],'straight'],
 ['straight_transparent_red',[255,0,0,255,255,0,0,0],'straight'],
 ['premult_transparent_black',[255,0,0,255,0,0,0,0],'premult'],
 ['wrong_double_multiply',[255,0,0,255,0,0,0,0],'straight'],
 ['wrong_straight_as_premult',[255,0,0,255,255,0,0,0],'premult']]){
 data[name]={white:sample(pixels,mode,[.5,.5]),black:sample(pixels,mode,[.5,.5],2,[0,0,0])};
}
data.atlas={boundary:sample([255,0,0,255,0,0,255,255],'straight',[.5,.5]),centerGuard:sample([255,0,0,255,0,0,255,255],'straight',[.25,.5]),extruded:sample([255,0,0,255,255,0,0,255,0,0,255,255,0,0,255,255],'straight',[.25,.5])};
// Explicit LOD chooses level without derivatives, isolates cross-cell contamination.
const c2=document.createElement('canvas'); c2.width=c2.height=1;
const g2=c2.getContext('webgl2',{alpha:false,preserveDrawingBuffer:true});
let mip={};
if(g2){
const compile=(kind,source)=>{const s=g2.createShader(kind);g2.shaderSource(s,source);g2.compileShader(s);if(!g2.getShaderParameter(s,g2.COMPILE_STATUS))throw Error(g2.getShaderInfoLog(s));return s};
const p2=g2.createProgram();g2.attachShader(p2,compile(g2.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 v=vec2((gl_VertexID << 1) & 2,gl_VertexID & 2);gl_Position=vec4(v*2.-1.,0.,1.);}'));
g2.attachShader(p2,compile(g2.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;uniform sampler2D tex;uniform vec2 xy;uniform float level;out vec4 outColor;void main(){outColor=textureLod(tex,xy,level);}'));
g2.linkProgram(p2);if(!g2.getProgramParameter(p2,g2.LINK_STATUS))throw Error(g2.getProgramInfoLog(p2));g2.useProgram(p2);
const m=g2.createTexture();g2.bindTexture(g2.TEXTURE_2D,m);
const texels=new Uint8Array(16*16*4);
for(let y=0;y<16;y++)for(let x=0;x<16;x++){let i=(y*16+x)*4;texels[i]=x<8?255:0;texels[i+2]=x<8?0:255;texels[i+3]=255;}
g2.texImage2D(g2.TEXTURE_2D,0,g2.RGBA,16,16,0,g2.RGBA,g2.UNSIGNED_BYTE,texels);g2.generateMipmap(g2.TEXTURE_2D);
g2.texParameteri(g2.TEXTURE_2D,g2.TEXTURE_MIN_FILTER,g2.LINEAR_MIPMAP_LINEAR);g2.texParameteri(g2.TEXTURE_2D,g2.TEXTURE_MAG_FILTER,g2.LINEAR);g2.texParameteri(g2.TEXTURE_2D,g2.TEXTURE_WRAP_S,g2.CLAMP_TO_EDGE);g2.texParameteri(g2.TEXTURE_2D,g2.TEXTURE_WRAP_T,g2.CLAMP_TO_EDGE);
for(let x of [.25,.375,.46]){mip[x]=[];for(let level=0;level<=4;level++){
g2.uniform2f(g2.getUniformLocation(p2,'xy'),x,.5);g2.uniform1f(g2.getUniformLocation(p2,'level'),level);g2.drawArrays(g2.TRIANGLES,0,3);
const pixel=new Uint8Array(4);g2.readPixels(0,0,1,1,g2.RGBA,g2.UNSIGNED_BYTE,pixel);mip[x].push([...pixel]);
}}
// Independent layers of equal per-cell dimensions, mipmaps don't combine layers.
const p3=g2.createProgram();g2.attachShader(p3,compile(g2.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 v=vec2((gl_VertexID << 1) & 2,gl_VertexID & 2);gl_Position=vec4(v*2.-1.,0.,1.);}'));
g2.attachShader(p3,compile(g2.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;precision highp sampler2DArray;uniform sampler2DArray tex;uniform vec3 xy;uniform float level;out vec4 outColor;void main(){outColor=textureLod(tex,xy,level);}'));
g2.linkProgram(p3);if(!g2.getProgramParameter(p3,g2.LINK_STATUS))throw Error(g2.getProgramInfoLog(p3));g2.useProgram(p3);
const layers=g2.createTexture();g2.bindTexture(g2.TEXTURE_2D_ARRAY,layers);
const array=new Uint8Array(8*16*2*4);
for(let i=0;i<8*16*2;i++){array[i*4]=i<8*16?255:0;array[i*4+2]=i<8*16?0:255;array[i*4+3]=255}
g2.texImage3D(g2.TEXTURE_2D_ARRAY,0,g2.RGBA8,8,16,2,0,g2.RGBA,g2.UNSIGNED_BYTE,array);g2.generateMipmap(g2.TEXTURE_2D_ARRAY);
g2.texParameteri(g2.TEXTURE_2D_ARRAY,g2.TEXTURE_MIN_FILTER,g2.LINEAR_MIPMAP_LINEAR);g2.texParameteri(g2.TEXTURE_2D_ARRAY,g2.TEXTURE_MAG_FILTER,g2.LINEAR);g2.texParameteri(g2.TEXTURE_2D_ARRAY,g2.TEXTURE_WRAP_S,g2.CLAMP_TO_EDGE);g2.texParameteri(g2.TEXTURE_2D_ARRAY,g2.TEXTURE_WRAP_T,g2.CLAMP_TO_EDGE);
mip.layerArray={};
for(let x of [.5,.75,.92]){mip.layerArray[x]=[];for(let level=0;level<=4;level++){
g2.uniform3f(g2.getUniformLocation(p3,'xy'),x,.5,0);g2.uniform1f(g2.getUniformLocation(p3,'level'),level);g2.drawArrays(g2.TRIANGLES,0,3);
const pixel=new Uint8Array(4);g2.readPixels(0,0,1,1,g2.RGBA,g2.UNSIGNED_BYTE,pixel);mip.layerArray[x].push([...pixel]);
}}
mip.error=g2.getError();
}
data.mip=mip;
return {context:gl.getParameter(gl.VERSION),renderer:gl.getParameter(gl.RENDERER),error:gl.getError(),data};
});
console.log(JSON.stringify(result,null,2));fs.writeFileSync(__dirname+'/results.json',JSON.stringify(result,null,2)+'\n');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
