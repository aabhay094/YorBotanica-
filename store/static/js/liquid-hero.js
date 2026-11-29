/* YOR BOTANICA — standalone WebGL2 botanical particle hero.
 * ~100k points are rendered in a shader. The static SVG remains visible when WebGL2
 * or image sampling is unavailable. No framework, bundler, or external runtime required. */
(() => {
  'use strict';
  const canvas = document.getElementById('liquid-hero');
  if (!canvas) return;
  const image = document.querySelector('.hero-static');
  const host = canvas.parentElement;
  const COUNT = 100000;
  const fallback = () => { canvas.style.display = 'none'; if (image) image.style.opacity = '1'; };
  if (!window.WebGL2RenderingContext || !canvas.getContext('webgl2')) { fallback(); return; }
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: false });
  if (!gl) { fallback(); return; }
  const vertex = `#version 300 es
    precision highp float;
    in vec2 a_target; in float a_seed;
    uniform vec2 u_resolution; uniform vec2 u_pointer; uniform float u_time; uniform float u_active;
    out float v_alpha; out float v_seed;
    void main(){
      vec2 p=a_target;
      vec2 d=p-u_pointer; float dist=max(length(d),0.001);
      float force=exp(-dist*0.000075)*u_active;
      vec2 away=normalize(d+vec2(0.0001))*force*min(150.0, 24000.0/dist);
      vec2 ripple=vec2(sin(u_time*1.1+a_seed*21.0),cos(u_time*.9+a_seed*15.0))*2.0;
      p += away + ripple*(0.35+force*2.0);
      vec2 clip=(p/u_resolution)*2.0-1.0; clip.y=-clip.y;
      gl_Position=vec4(clip,0.0,1.0);
      gl_PointSize=1.0 + mod(a_seed*19.0,2.2);
      v_alpha=0.48+0.52*abs(sin(a_seed*37.0+u_time*.25)); v_seed=a_seed;
    }`;
  const fragment = `#version 300 es
    precision highp float; in float v_alpha; in float v_seed; out vec4 outColor;
    void main(){ vec2 c=gl_PointCoord-vec2(.5); float r=length(c); if(r>.5) discard;
      float a=smoothstep(.5,.05,r)*v_alpha; vec3 lime=vec3(.655,.957,.196); vec3 sage=vec3(.231,.561,.482);
      outColor=vec4(mix(sage,lime,fract(v_seed*11.7)),a*.92); }`;
  function shader(type, src) { const s=gl.createShader(type); gl.shaderSource(s,src); gl.compileShader(s); if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){ console.warn(gl.getShaderInfoLog(s)); gl.deleteShader(s); return null;} return s; }
  const vs=shader(gl.VERTEX_SHADER,vertex), fs=shader(gl.FRAGMENT_SHADER,fragment); if(!vs||!fs){fallback();return;}
  const program=gl.createProgram(); gl.attachShader(program,vs); gl.attachShader(program,fs); gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS)){fallback();return;} gl.useProgram(program);
  const targetLoc=gl.getAttribLocation(program,'a_target'), seedLoc=gl.getAttribLocation(program,'a_seed');
  const resLoc=gl.getUniformLocation(program,'u_resolution'), ptrLoc=gl.getUniformLocation(program,'u_pointer'), timeLoc=gl.getUniformLocation(program,'u_time'), activeLoc=gl.getUniformLocation(program,'u_active');
  let width=1,height=1,pointer={x:-10000,y:-10000},active=0,started=performance.now(), raf=0;
  const positions=new Float32Array(COUNT*2), seeds=new Float32Array(COUNT);
  // A plant-shaped target field: sampled image pixels define the silhouette when available.
  function makeTargets(){
    const iw=480, ih=480, off=document.createElement('canvas'); off.width=iw; off.height=ih; const ctx=off.getContext('2d',{willReadFrequently:true});
    let pixels=null;
    try { if(image && image.complete && image.naturalWidth){ctx.drawImage(image,0,0,iw,ih);pixels=ctx.getImageData(0,0,iw,ih).data;} } catch(e) { pixels=null; }
    const accepted=[];
    if(pixels){ for(let y=0;y<ih;y+=2) for(let x=0;x<iw;x+=2){let i=(y*iw+x)*4;if(pixels[i+3]>25 && (pixels[i+1]>70 && pixels[i+1]>pixels[i]*1.15)) accepted.push([x,y]);} }
    if(accepted.length<100){
      // Procedural leaf silhouette fallback; still retains the crisp static illustration beneath it.
      for(let j=0;j<12000;j++){const t=Math.random()*Math.PI*2; const leaf=Math.floor(Math.random()*5); let x,y;
        if(leaf===0){x=240+Math.sin(t)*90*Math.cos(t);y=255+Math.cos(t)*120;}
        else if(leaf===1){x=240+Math.sin(t)*120;y=190+Math.cos(t)*65;}
        else if(leaf===2){x=240+Math.sin(t)*55;y=300+Math.cos(t)*90;}
        else if(leaf===3){x=240+(Math.random()-.5)*140;y=370+Math.random()*70;}
        else{x=240+Math.sin(t)*95;y=230+Math.cos(t)*95;}
        accepted.push([Math.max(0,Math.min(479,x)),Math.max(0,Math.min(479,y))]); }
    }
    for(let i=0;i<COUNT;i++){const pt=accepted[(Math.random()*accepted.length)|0]; positions[i*2]=pt[0]/iw;positions[i*2+1]=pt[1]/ih;seeds[i]=Math.random();}
  }
  function resize(){const rect=host.getBoundingClientRect(); const dpr=Math.min(window.devicePixelRatio||1,2); width=Math.max(1,Math.floor(rect.width*dpr));height=Math.max(1,Math.floor(rect.height*dpr));canvas.width=width;canvas.height=height;canvas.style.width='100%';canvas.style.height='100%';gl.viewport(0,0,width,height);gl.uniform2f(resLoc,width,height);}
  function mapTargets(){const rect=host.getBoundingClientRect();const scale=Math.min(width,height)*.93;const ox=(width-scale)/2, oy=(height-scale)/2;const mapped=new Float32Array(COUNT*2);for(let i=0;i<COUNT;i++){mapped[i*2]=ox+positions[i*2]*scale;mapped[i*2+1]=oy+positions[i*2+1]*scale;}return mapped;}
  makeTargets();
  let targetBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,targetBuffer);gl.bufferData(gl.ARRAY_BUFFER,mapTargets(),gl.STATIC_DRAW);gl.enableVertexAttribArray(targetLoc);gl.vertexAttribPointer(targetLoc,2,gl.FLOAT,false,0,0);
  const seedBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,seedBuffer);gl.bufferData(gl.ARRAY_BUFFER,seeds,gl.STATIC_DRAW);gl.enableVertexAttribArray(seedLoc);gl.vertexAttribPointer(seedLoc,1,gl.FLOAT,false,0,0);
  gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE);gl.clearColor(0,0,0,0);
  function pointerMove(e){const r=canvas.getBoundingClientRect(),d= Math.min(window.devicePixelRatio||1,2);pointer.x=(e.clientX-r.left)*d;pointer.y=(e.clientY-r.top)*d;active=1;}
  function pointerLeave(){active=0;}
  canvas.addEventListener('pointermove',pointerMove,{passive:true});canvas.addEventListener('pointerdown',pointerMove,{passive:true});host.addEventListener('pointerleave',pointerLeave,{passive:true});
  const observer=new ResizeObserver(()=>{resize();gl.bindBuffer(gl.ARRAY_BUFFER,targetBuffer);gl.bufferData(gl.ARRAY_BUFFER,mapTargets(),gl.STATIC_DRAW);});observer.observe(host);resize();
  function draw(now){if(!document.documentElement.contains(canvas)){cancelAnimationFrame(raf);observer.disconnect();return;}gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform2f(ptrLoc,pointer.x,pointer.y);gl.uniform1f(timeLoc,(now-started)/1000);gl.uniform1f(activeLoc,active);gl.drawArrays(gl.POINTS,0,COUNT);raf=requestAnimationFrame(draw);}
  if(image && !image.complete) image.addEventListener('load',()=>{makeTargets();gl.bindBuffer(gl.ARRAY_BUFFER,targetBuffer);gl.bufferData(gl.ARRAY_BUFFER,mapTargets(),gl.STATIC_DRAW);},{once:true});
  image?.addEventListener('error',fallback,{once:true}); raf=requestAnimationFrame(draw);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)cancelAnimationFrame(raf);else raf=requestAnimationFrame(draw);});
})();
