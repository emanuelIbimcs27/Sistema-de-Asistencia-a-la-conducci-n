'use strict';
const el=id=>document.getElementById(id), canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
const pick=el('pieza'),sep=el('sep'),zoom=el('zoom'),giro=el('giro');
partes.forEach(([name],i)=>pick.add(new Option(name,i)));
let yaw=.61,pitch=.33,isolated=false,faces=[],pending=false;
const rgb=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
const meshes=formas.map(([id,col,v,f])=>({id,col:rgb(col),v,f}));
function draw(){
 const w=canvas.clientWidth,h=canvas.clientHeight,dpr=Math.min(devicePixelRatio||1,2);
 canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
 const index=+pick.value,e=+sep.value/100,items=meshes.filter(m=>!isolated||m.id===index);
 let min=[Infinity,Infinity,Infinity],max=min.map(x=>-x);
 for(const m of items)for(const v of m.v)for(let k=0;k<3;k++){const a=v[k]+partes[m.id][2][k]*e;min[k]=Math.min(min[k],a);max[k]=Math.max(max[k],a)}
 const center=min.map((v,k)=>(v+max[k])/2),cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 const radius=Math.max(.15,Math.hypot(...max.map((x,i)=>x-min[i]))/2);
 const sc=Math.min(w*.48,h*.42)/radius*zoom.value/100;faces=[];
 for(const m of items){
 const projected=m.v.map(v=>{let [x,y,z]=v.map((a,k)=>a+partes[m.id][2][k]*e-center[k]);let d=sy*x+cy*z;return [w*.5+(cy*x-sy*z)*sc,h*.55-(cp*y-sp*d)*sc,sp*y+cp*d]});
 for(const f of m.f){const [a,b,c]=f.map(i=>projected[i]);const ux=(b[0]-a[0])/sc,uy=(a[1]-b[1])/sc,uz=b[2]-a[2],vx=(c[0]-a[0])/sc,vy=(a[1]-c[1])/sc,vz=c[2]-a[2];
 let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,L=Math.hypot(nx,ny,nz)||1;
 const light=.73+.32*(-nx*.32+ny*.76+nz*.48)/L;
 const color=m.col.map((ch,k)=>Math.max(0,Math.min(255,Math.round((index===m.id&&!isolated?ch*.56+[28,187,142][k]*.44:ch)*light))));
 faces.push({a,b,c,z:(a[2]+b[2]+c[2])/3,id:m.id,fill:'rgb('+color.join(',')+')'});}}
 faces.sort((a,b)=>a.z-b.z);for(const {a,b,c,fill} of faces){ctx.fillStyle=ctx.strokeStyle=fill;ctx.lineWidth=.55;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(c[0],c[1]);ctx.closePath();ctx.fill();ctx.stroke()}
}
function redraw(){if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;draw()})}}
function update(){const i=+pick.value;if(i<0)isolated=false;el('nombre').textContent=i<0?'Vehículo completo':partes[i][0];el('detalle').textContent=i<0?'Arrastra para girar. Toca una pieza o elígela en la lista para explorar su función.':partes[i][1];el('solo').disabled=i<0;el('solo').textContent=isolated?'Ver conjunto':'Aislar pieza';redraw()}
pick.onchange=update;el('solo').onclick=()=>{isolated=!isolated;update()};sep.oninput=zoom.oninput=redraw;giro.oninput=()=>{yaw=giro.value*Math.PI/180;redraw()};
el('reset').onclick=()=>{pick.value=-1;sep.value=0;zoom.value=100;giro.value=35;yaw=.61;pitch=.33;update()};
let drag;
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]};
canvas.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=Math.max(-1.45,Math.min(1.45,drag[3]+(e.clientY-drag[1])*.009));giro.value=Math.atan2(Math.sin(yaw),Math.cos(yaw))*180/Math.PI;redraw()};
canvas.onpointerup=e=>{if(!drag)return;let dist=Math.hypot(e.clientX-drag[0],e.clientY-drag[1]);drag=null;if(dist>5)return;const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;const cross=(a,b)=>(x-a[0])*(b[1]-a[1])-(y-a[1])*(b[0]-a[0]);for(let i=faces.length-1;i>=0;i--){const {a,b,c,id}=faces[i],v=[cross(a,b),cross(b,c),cross(c,a)];if(Math.abs(v.reduce((s,k)=>s+k,0))>.05&&(v.every(k=>k>=0)||v.every(k=>k<=0))){pick.value=id;update();break}}};canvas.onpointercancel=()=>{drag=null};new ResizeObserver(redraw).observe(canvas);update();
