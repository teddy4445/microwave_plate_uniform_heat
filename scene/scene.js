const T=THREE, canvas=document.querySelector('canvas'), r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
const scene=new T.Scene(), cam=new T.OrthographicCamera(-4,4,3,-3,.1,100)
scene.background=new T.Color(0xffffff)
const mat=(c,metal=.08,rough=.49)=>new T.MeshStandardMaterial({color:c,metalness:metal,roughness:rough,side:T.DoubleSide})
function mesh(g,m,x=0,y=0,z=0,parent=scene){
 let o=new T.Mesh(g,typeof m==='number'?mat(m):m);o.position.set(x,y,z);o.receiveShadow=o.castShadow=true;parent.add(o);return o}
const box=(w,h,d,m,x,y,z,p)=>mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p)
function panel(w,h,d,rad,m,x,y,z){
 let s=new T.Shape(),a=w/2-rad,b=h/2-rad
 s.moveTo(-a,-h/2);s.lineTo(a,-h/2);s.quadraticCurveTo(w/2,-h/2,w/2,-b);s.lineTo(w/2,b);s.quadraticCurveTo(w/2,h/2,a,h/2);s.lineTo(-a,h/2);s.quadraticCurveTo(-w/2,h/2,-w/2,b);s.lineTo(-w/2,-b);s.quadraticCurveTo(-w/2,-h/2,-a,-h/2)
 return mesh(new T.ExtrudeGeometry(s,{depth:d-.02,bevelSize:.01,bevelThickness:.01,bevelSegments:3}),m,x,y,z-d/2+.01)
}
let seed=45;function rand(){return (seed=seed*16807%2147483647)/2147483647}
const dark=mat(0x202a36,.36),edge=mat(0x515e6c,.46),silver=mat(0xb2bdc5,.28),wall=mat(0xd7e0e2,.16),black=mat(0x10161b),white=mat(0xf9faf4)
const disk=(a,b,h,m,x,y,z,p)=>mesh(new T.CylinderGeometry(a,b,h,128),m,x,y,z,p)
const ring=(a,b,m,x,y,z,p)=>{let o=mesh(new T.TorusGeometry(a,b,14,144),m,x,y,z,p);o.rotation.x=Math.PI/2;return o}
for(let x of [-2.8,2.8])for(let z of [-1.5,1.5])disk(.27,.24,.17,black,x,.09,z)
panel(6.65,.4,4.39,.12,dark,0,.36,0)
panel(6.59,.13,4.36,.05,edge,0,.445,0)
box(5.43,.055,4.17,silver,-.5,.54,0)
panel(6.65,3.59,.27,.14,edge,0,1.965,-2.06)
panel(5.54,3.04,.085,.09,wall,-.45,2.03,-1.885)
panel(4.89,2.52,.032,.18,silver,-.49,2.03,-1.825)
panel(4.82,2.45,.035,.18,wall,-.49,2.03,-1.798)
for(let i=0;i<16;i++)for(let j=0;j<6;j++)mesh(new T.CircleGeometry(.033,10),edge,-2.52+i*.109,2.28+j*.102,-1.77)
panel(.28,3.45,4.17,.06,dark,-3.183,2.03,.085)
box(.045,2.91,3.93,wall,-3.02,2.015,.07)
panel(1.23,3.47,4.22,.11,dark,2.714,2.02,.05)
box(.04,2.91,3.89,wall,2.075,2.015,.07)
box(5.27,.22,.45,edge,-.48,3.64,-1.69)
box(5.23,.055,.31,0xd7e1e4,-.48,3.52,-1.64)
for(let i=0;i<14;i++)box(.018,.037,1.17,black,2.29+i*.061,3.76,-1)
panel(1.11,3.19,.1,.06,black,2.724,2.005,2.162)
function label(str,y,size,colour='#f4faf9'){
 let c=document.createElement('canvas');c.width=512;c.height=160;let ctx=c.getContext('2d');ctx.font='bold '+size+'px monospace';ctx.fillStyle=colour;ctx.textAlign='center';ctx.fillText(str,256,115)
 let tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace
 let o=mesh(new T.PlaneGeometry(.99,.31),new T.MeshBasicMaterial({map:tex,transparent:true}),2.73,y,2.235);o.castShadow=false
}
label('01:00',3.19,136,'#a4f5f0')
for(let j=0;j<2;j++)for(let i=0;i<3;i++)panel(.19,.07,.024,.02,edge,2.439+i*.284,2.8-j*.21,2.225)
label('POWER',2.31,66)
for(let j=0;j<2;j++){
 let y=1.88-j*.85
 for(let [a,z,m] of [[.324,2.23,edge],[.288,2.31,silver],[.249,2.395,dark]]){let o=disk(a,a,.09,m,2.73,y,z);o.rotation.x=Math.PI/2}
 box(.022,.105,.01,white,2.73,y+.16,2.446)
}
label('TIME',.593,62)
for(let y of [1,2.97])panel(.077,.205,.04,.016,black,-3.18,y,2.177)
let cx=-.468,cz=.144
ring(1.32,.047,edge,cx,.619,cz)
for(let i=0;i<3;i++)disk(.085,.085,.1,edge,cx+1.32*Math.cos(i*2.094),.63,cz+1.32*Math.sin(i*2.094))
disk(1.939,1.91,.083,mat(0x9bb5bd,.23),cx,.74,cz);ring(1.91,.029,0xd4e6e7,cx,.782,cz)
let dish=new T.Group();scene.add(dish);dish.position.set(cx,.792,cz)
let profile=[[0,.047],[1.09,.047],[1.10,.006],[1.17,.006],[1.2,.047],[1.32,.058],[1.65,.155],[1.762,.212],[1.76,.246],[1.712,.25],[1.53,.177],[1.31,.114],[0,.114]]
mesh(new T.LatheGeometry(profile.map(p=>new T.Vector2(...p)),180),mat(0xfefdfa,.03,.22),0,0,0,dish)
ring(1.72,.009,0x395d70,0,.25,0,dish)
let pizza=new T.Group();dish.add(pizza);pizza.position.y=.12
function surface(rad,y,h,color,amp){
 let o=disk(rad,rad*.98,h,color,0,y,0,pizza),v=o.geometry.attributes.position
 for(let i=0;i<v.count;i++){let x=v.getX(i),z=v.getZ(i),a=Math.atan2(x,z),w=1+.011*Math.cos(a*7)+.013*Math.sin(a*13)
 v.setXYZ(i,x*w,v.getY(i)+amp*Math.sin(9*x+4*z)*Math.cos(z*11),z*w)}
 o.geometry.computeVertexNormals()
}
surface(1.365,.114,.195,0xbb6528,.015);surface(1.28,.211,.036,0xac3114,.012);surface(1.237,.239,.037,0xf5b240,.014)
let crust=ring(1.33,.125,0xdf8e36,0,.164,0,pizza),v=crust.geometry.attributes.position
for(let i=0;i<v.count;i++){let x=v.getX(i),y=v.getY(i),a=Math.atan2(x,y),w=1+.015*Math.sin(9*a)+.009*Math.sin(23*a);v.setXYZ(i,w*x,w*y,v.getZ(i)+.019*Math.sin(16*a)+.007*Math.cos(45*a))}crust.geometry.computeVertexNormals()
for(let i=0;i<620;i++){
 let a=rand()*6.283,d=1.18*Math.sqrt(rand()),m=[0xef982f,0xffdc74,0xfae298,0xdd6a24,0xffc45b][i%5]
 let o=disk(.025+rand()*.096,.05,.012,m,d*Math.cos(a),.256+rand()*.013,d*Math.sin(a),pizza);o.scale.z=.72;o.rotation.y=a;o.castShadow=false
}
for(let [n,d] of [[12,.988],[6,.55],[1,0]])for(let i=0;i<n;i++){
 let a=6.283*i/n+.19+d*.45,x=d*Math.cos(a),z=d*Math.sin(a)
 disk(.178,.174,.027,0x9c2913,x,.289,z,pizza);disk(.16,.156,.009,0xc83c1d,x,.305,z,pizza)
 for(let j=0;j<15;j++){let b=rand()*6.28,t=.14*Math.sqrt(rand());disk(.007+rand()*.014,.009,.005,j%3?0x942516:0xf69754,x+t*Math.cos(b),.311,z+t*Math.sin(b),pizza).castShadow=false}
}
for(let i=0;i<14;i++){
 let a=i*2.399,d=.35+rand()*.8
 let o=mesh(new T.SphereGeometry(.081,14,9),i%2?0x537732:0x36651b,d*Math.sin(a),.324,d*Math.cos(a),pizza);o.scale.set(.66,.21,1.54);o.rotation.y=a+.46
}
const floor=mesh(new T.PlaneGeometry(40,40),new T.ShadowMaterial({opacity:.15}),0,-.003,0);floor.rotation.x=-Math.PI/2;floor.castShadow=false
scene.add(new T.HemisphereLight(0xf5f8ff,0xe0e6eb,1.67))
function light(x,y,z,p,c,shadow){let l=new T.DirectionalLight(c,p);l.position.set(x,y,z);scene.add(l);if(shadow){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-6,right:6,bottom:-6,top:6,near:.1,far:40});l.shadow.bias=-.00015;l.shadow.normalBias=.009}}
light(-3,10,6,2,0xfff6e7,true);light(6,3,6,.83,0xe6f4ff);light(0,5,-4,.65,0xffffff)
let yaw=-.19,tilt=.57,zoom=1
function draw(){
 let W=innerWidth,H=innerHeight,w=Math.max(8.9,6.95*W/H)/zoom
 r.setPixelRatio(Math.min(devicePixelRatio,2));r.setSize(W,H)
 Object.assign(cam,{left:-w/2,right:w/2,top:w*H/W/2,bottom:-w*H/W/2})
 cam.position.set(15*Math.sin(yaw)*Math.cos(tilt),1.78+15*Math.sin(tilt),15*Math.cos(yaw)*Math.cos(tilt))
 cam.lookAt(0,1.78,0);cam.updateProjectionMatrix();r.render(scene,cam)
}
canvas.onpointerdown=e=>canvas.setPointerCapture(e.pointerId)
canvas.onpointermove=e=>{if(canvas.hasPointerCapture(e.pointerId)){yaw+=e.movementX*.006;tilt=Math.min(1.42,Math.max(.08,tilt+e.movementY*.005));draw()}}
canvas.onwheel=e=>{zoom=Math.max(.68,Math.min(2.2,zoom*Math.exp(-e.deltaY*.001)));draw()}
canvas.ondblclick=()=>{yaw=-.19;tilt=.57;zoom=1;draw()}
window.onresize=draw;draw();window.ready=true
