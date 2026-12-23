// Batch fixed pieces, keeping articulated models independent.
root.updateMatrixWorld(true)
const batches=new Map()
root.traverse(o=>{
 if(!o.isMesh||o.material.transparent||o.material.map)return
 let key=o.geometry.uuid+(o.userData.region||"")
 if(!batches.has(key))batches.set(key,[])
 batches.get(key).push(o)
})
for(let items of batches.values()){
 if(items.length<4)continue
 let batch=new T.InstancedMesh(items[0].geometry,new T.MeshStandardMaterial({roughness:.78}),items.length)
 items.forEach((m,i)=>{batch.setMatrixAt(i,m.matrixWorld);batch.setColorAt(i,m.material.color);m.removeFromParent()})
 batch.userData.region=items[0].userData.region
 batch.castShadow=batch.receiveShadow=true;scene.add(batch)
}
const $=s=>document.querySelector(s)
const chapters={
 md:['Ellicott City',176,762,305,'I grew up in Ellicott City, Maryland.',['mail','bridge','cm']],
 mail:['A postcard from Maryland',138,803,134,'Ellicott City, Maryland',['md']],
 bridge:['Pittsburgh',429,746,342,'Allegheny River',['md','shops','cm']],
 cm:['Carnegie Mellon',698,652,467,'Apple Integrated Systems Scholar · Pittsburgh, PA',['shops','work','ms']],
 shops:['Pittsburgh favorites',570,651,252,'Treat · Crêpes Parisiennes · Tina’s · Mercurio’s · Kiin Lao',['cm']],
 ms:['Microsoft',986,587,234,'Internship',['intel','apple']],
 intel:['Intel',1051,458,221,'Internship',['ms','apple']],
 apple:['Apple',1125,327,230,'Internship',['intel','sf']],
 sf:['San Francisco',1358,189,435,'Home today.',['car','nv']],
 car:['Cable car',1375,511,210,'San Francisco, CA',['sf','nv']],
 nv:['NVIDIA',1265,826,315,'ASIC design · San Francisco, CA',['work','sf']],
 work:['Selected work',1263,818,378,'',['p0','p1','p2','p3']]
}
const work=['Riptide-1 Tapeout','Network on Chip','SRAM Design and Layout','Superscalar RISC-V Core']
work.forEach((name,i)=>{
 chapters['p'+i]=[name,1265,821,255,['Chip fabrication','On-chip interconnect','Memory circuits','Processor architecture'][i],['work','cm']]
 $('#list').insertAdjacentHTML('beforeend','<button data-id="p'+i+'"><i>0'+(i+1)+'</i>'+name+'</button>')
})
const captions={md:[55,867],cm:[663,777],sf:[1188,132]}
for(let [id] of Object.entries(captions))$('nav').insertAdjacentHTML('beforeend','<button data-id="'+id+'">'+chapters[id][0]+(id==='cm'?'<span>Apple Integrated Systems Scholar</span>':'')+'</button>')
let active='',portrait,scale,originX,originY,view
function resize(){
 const w=innerWidth,h=innerHeight;portrait=h>w
 scale=Math.min(w/1586,h/992);originX=(w-1586*scale)/2;originY=(h-992*scale)/2+(portrait?h*.055:0)
 renderer.setSize(w,h);renderer.setPixelRatio(Math.min(2,Math.max(1.5,devicePixelRatio),3200/w))
 for(let [id,[x,y]] of Object.entries(captions)){
 const b=$('nav [data-id='+id+']');b.style.left=originX+x*scale+'px';b.style.top=originY+y*scale+'px'}
 draw()
}
// Multiple maps often finish decoding together. Issue one draw for that frame.
let pendingDraw=0
function redrawWhenReady(){
 if(!pendingDraw)pendingDraw=requestAnimationFrame(()=>{pendingDraw=0;draw()})
}
window.addEventListener('resize',resize);resize()
function clearGardenPointer(){
 visitor.set(-5000,-5000)
 motion.orchard?.pointer(-5000,-5000,0)
 motion.hover('')
}
function select(id){
 clearGardenPointer();active=id;draw();document.body.classList.toggle('focus',!!id);$('aside').hidden=!id;$('#tip').hidden=true
 if(!id){$('#home').focus({preventScroll:true});return}
 let [name,,,,copy,links]=chapters[id];$('h1').textContent=name;$('p').textContent=copy
 $('#links').innerHTML=links.map(k=>'<button data-id="'+k+'">'+chapters[k][0]+' ↗</button>').join('')
 $('#back').focus({preventScroll:true,focusVisible:false})
}
document.addEventListener('click',e=>{let b=e.target.closest('[data-id]');if(b)select(b.dataset.id)})
$('#home').onclick=$('#back').onclick=()=>select('')
window.onkeydown=e=>{if(e.key==='Escape')select('')}
// Bounds in artboard space, with small targets given priority
const zones=[['mail',108,776,163,862],['md',31,662,309,874],['shops',454,580,673,711],['bridge',301,651,550,835],['cm',333,533,935,790],['ms',927,532,1061,670],['intel',968,400,1142,532],['apple',1080,267,1184,399],['sf',1196,69,1558,304],['nv',1180,769,1345,889]]
function hit(e){
 let x=view[0]+(e.clientX-innerWidth/2)*view[2]/innerWidth,y=view[1]+(e.clientY-innerHeight/2)*view[2]/innerWidth
 if(Math.abs(x-chapters.car[1])<32&&Math.abs(y-chapters.car[2])<43)return 'car'
 if(motion.progress>.25&&Math.abs(x-144)<56&&y>714&&y<842)return 'mail'
 return zones.find(([,l,t,r,b])=>x>l&&x<r&&y>t&&y<b)?.[0]||''
}
canvas.onpointermove=e=>{
 if(e.pointerType!=='touch'){
  const scale=view[2]/innerWidth
  visitor.set(view[0]+(e.clientX-innerWidth/2)*scale,view[1]+(e.clientY-innerHeight/2)*scale)
  motion.orchard?.pointer(visitor.x,visitor.y,e.timeStamp)
 }

 const id=hit(e),tip=$('#tip');motion.hover(e.pointerType==='touch'?'':id);tip.hidden=id==='mail'||id==='apple'||!id||id===active||e.pointerType==='touch'
 canvas.style.cursor=id&&id!=='mail'?'pointer':'default'
 if(id){tip.textContent=chapters[id][0];tip.style.left=Math.min(innerWidth-240,e.clientX+13)+'px';tip.style.top=e.clientY+16+'px'}
}
canvas.onpointerleave=()=>{clearGardenPointer();$('#tip').hidden=true}
canvas.onclick=e=>{const id=hit(e);if(id==='mail'&&e.pointerType!=='touch')return;select(id===active?'':id)}
// Set the camera only when the selected detail or viewport changes.
function draw(){
 const w=innerWidth,h=innerHeight
 let target=[793,496-(portrait?h*.055/scale:0),w/scale]
 if(active){
 let [,x,y,size]=chapters[active],span=portrait?size*1.15:Math.max(size*1.7,size*.83*w/h)
 target=[x-(portrait?0:.16*span),y+(portrait?.16*span*h/w:0),span]}
 view=target
 const [x,y,width]=view,height=width*h/w
 Object.assign(camera,{left:-width/2,right:width/2,top:height/2,bottom:-height/2});camera.updateProjectionMatrix()
 const elevation=active==='mail'?.32:pitch
 motion.sync()
 aimEllicott(elevation)
 const center=new V(x,0,Z(y))
 camera.position.copy(center).add(new V(0,Math.sin(elevation),Math.cos(elevation)).multiplyScalar(4300))
 camera.lookAt(center)
 if(worldVisible)drawStill()
}

// Direct links for reviewing individual stills.
const initialChapter=location.hash.slice(1)
if(Object.hasOwn(chapters,initialChapter))select(initialChapter)

const nightSwitch=document.getElementById('night')
if(nightSwitch){
 function applyNight(on){
  nightMode.value=on
  ellicottModel.userData.lightMail?.(on)
  document.body.classList.toggle('night',on)
  nightSwitch.setAttribute('aria-checked',String(on))
  renderer.setClearColor(on?0x060911:0xffffff,1)
  railInk.color.setHex(on?0x727e99:0x191814)
  for(const shadow of [smudge,root.getObjectByName("Walk shadow")?.material]){
   shadow?.color.setHex(on?0x000000:0xffffff)
  }
  if(worldVisible)drawStill()
 }
 try{applyNight(localStorage.getItem('portfolio-night')==='on')}catch{}
 nightSwitch.onclick=()=>{
  applyNight(!nightMode.value)
  try{localStorage.setItem('portfolio-night',nightMode.value?'on':'off')}catch{}
 }
}
