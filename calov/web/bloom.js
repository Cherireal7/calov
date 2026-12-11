/* Original procedural form. No external assets, shaders, or animation dependencies. */
(()=>{
 const canvas=document.getElementById('bloom'),ctx=canvas.getContext('2d',{alpha:true});
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let input=0,energy=0,phase=0,last=0,width=0,height=0,output=null;
 let frames=0,lastMuted=false;
 const response=new Float32Array(256);
 window.calovVisual={input(value){input=Math.min(1,value*18);},output(media,context){try{const source=context.createMediaElementSource(media);output=context.createAnalyser();output.fftSize=256;source.connect(output);output.connect(context.destination);}catch{output=null;}},metrics(){return {energy,frames,width,height};}};
 function resize(){const box=canvas.getBoundingClientRect();width=box.width;height=box.height;const dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);frames=0;}
 new ResizeObserver(resize).observe(canvas);
 addEventListener("calov-theme",()=>{frames=0;});
 function point(theta,phi,t,e){
  const s=Math.sin(phi),c=Math.cos(phi);
  const petal=Math.cos(7*theta+1.3*c+t*.17);
  const ripple=.035*Math.sin(17*phi-3*theta+t*.25);
  const radius=.80+(.13+e*.09)*petal*s*s+ripple;
  let x=radius*s*Math.cos(theta),y=radius*c,z=radius*s*Math.sin(theta);
  // Tilt the botanical form, revealing its folds and the hollow near its pole.
  const twist=.35*c+t*.06;
  const xx=x*Math.cos(twist)+z*Math.sin(twist);z=-x*Math.sin(twist)+z*Math.cos(twist);x=xx;
  const yy=y*.83-z*.55;z=y*.55+z*.83;y=yy;
  return [x,y,z];
 }
 function draw(time){requestAnimationFrame(draw);if(document.hidden)return;
  const status=document.body.dataset.state||'muted';
  const muted=status==='muted',rate=muted||reduced.matches?100:33;
  if(muted&&lastMuted&&frames>0&&energy<.001)return;lastMuted=muted;if(time-last<rate)return;const dt=Math.min((time-last)/1000,.1);last=time;
  let level=muted?0:input;
  if(status==='speaking'&&output){output.getFloatTimeDomainData(response);level=Math.min(1,Math.sqrt(response.reduce((a,v)=>a+v*v,0)/response.length)*6);}
  energy+=(level-energy)*(level>energy?.38:.10);
  if(!reduced.matches&&!muted)phase+=dt*(status==='thinking'?.8:.38+energy*.6);
  ctx.clearRect(0,0,width,height);const scale=Math.min(width,height)*(.39+energy*.055);
  ctx.save();ctx.translate(width/2,height/2);
  // Fine contour lines build a translucent, folded blue bloom.
  for(let band=0;band<87;band++){
   const phi=.065+(Math.PI-.13)*band/86;
   const color=document.documentElement.dataset.theme==='dark'?'145,185,255':muted?'57,99,164':'41,88,185';
   ctx.beginPath();let depth=0;
   for(let i=0;i<=180;i++){
    const theta=i/180*Math.PI*2;
    const [x,y,z]=point(theta,phi,phase,reduced.matches?0:energy);depth+=z;
    const perspective=1+z*.18;
    const px=x*scale*perspective,py=y*scale*perspective;
    if(i===0)ctx.moveTo(px,py);else ctx.lineTo(px,py);
   }
   ctx.strokeStyle=`rgba(${color},${.14+Math.sin(phi)*.32})`;ctx.lineWidth=.55;ctx.stroke();
  }
  for(let rib=0;rib<105;rib++){
   const theta=rib/105*Math.PI*2;
   ctx.beginPath();let depth=0;
   for(let i=0;i<=95;i++){
    const phi=.06+i/95*(Math.PI-.12);const [x,y,z]=point(theta,phi,phase,reduced.matches?0:energy);depth+=z;
    const perspective=1+z*.18;const px=x*scale*perspective,py=y*scale*perspective;
    if(i===0)ctx.moveTo(px,py);else ctx.lineTo(px,py);
   }
   ctx.strokeStyle=`rgba(${document.documentElement.dataset.theme==='dark'?'130,175,255':'49,104,200'},${.10+Math.max(0,depth/96)*.40})`;ctx.lineWidth=.52;ctx.stroke();
  }
  ctx.restore();frames++;
 }
 resize();requestAnimationFrame(draw);
})();
