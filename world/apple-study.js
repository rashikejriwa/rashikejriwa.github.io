// Compare the actual runtime geometry and lighting in one fixed view.
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const studyHill=root.getObjectByName('hill')
if(!studyHill.getObjectByName(originalFruit[0][0])){
 for(const part of originalFruit)mesh(studyHill,paintedSurface(),blenderGeometry('hill',part)).name=part[0]
}
const orchard=makeOrchard(reduced)
const options=[...document.querySelectorAll('[data-style]')]
let view,style,last=0,raf
function draw(){
 const w=innerWidth,h=innerHeight
 const vertical=w<h
 const span=vertical?Math.max(166,300*w/h):Math.max(242,218*w/h)
 view=[1125-(vertical?0:.155*span),322-(vertical?.14*span*h/w:0),span]
 renderer.setSize(w,h)
 renderer.setPixelRatio(Math.min(2,Math.max(1.5,devicePixelRatio),3200/w))
 Object.assign(camera,{left:-span/2,right:span/2,top:span*h/w/2,bottom:-span*h/w/2})
 camera.updateProjectionMatrix()
 const center=new V(view[0],0,Z(view[1]))
 camera.position.copy(center).add(new V(0,depth,Math.cos(pitch)).multiplyScalar(4300))
 camera.lookAt(center)
 drawStill()
}
function redrawWhenReady(){motion.wake()}
function step(now){
 raf=null
 const dt=last?Math.min(.08,(now-last)/1000):0
 last=now
 if(!reduced.matches){
  gardenTime.value+=dt
  gardenResponse(dt)
  orchard.update(dt,gardenTime.value)
  motion.wake()
 }
 drawStill()
}
const motion={wake(){if(!raf)raf=requestAnimationFrame(step)}}
function choose(key){
 style=['A','B','C'].includes(key)?key:'A'
 orchard.setStyle(style,fruitModels)
 for(const b of options)b.setAttribute('aria-pressed',String(b.dataset.style===style))
 if(worldVisible)drawStill()
}
for(const b of options)b.onclick=()=>{
 if(location.hash==='#'+b.dataset.style)choose(b.dataset.style)
 else location.hash=b.dataset.style
}
window.onhashchange=()=>choose(location.hash.slice(1))
window.onhashchange()
canvas.onpointermove=e=>{
 if(!worldVisible)return
 const scale=view[2]/innerWidth
 visitor.set(view[0]+(e.clientX-innerWidth/2)*scale,view[1]+(e.clientY-innerHeight/2)*scale)
 orchard.pointer(visitor.x,visitor.y,e.timeStamp)
}
canvas.onpointerleave=()=>{visitor.set(-5000,-5000);orchard.pointer(-5000,-5000,0)}
reduced.onchange=()=>{
 gardenTime.value=0;gardenResponse(0,true);orchard.reduceMotion();motion.wake()
}
window.onresize=()=>{if(worldVisible)draw()}
