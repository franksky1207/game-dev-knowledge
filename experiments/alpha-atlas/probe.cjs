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
return {context:gl.getParameter(gl.VERSION),renderer:gl.getParameter(gl.RENDERER),error:gl.getError(),data};
});
console.log(JSON.stringify(result,null,2));fs.writeFileSync(__dirname+'/results.json',JSON.stringify(result,null,2)+'\n');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
