// The tree, emblem and five removable fruits share a canopy pivot.
function makeOrchard(reduced){
 const hill=root.getObjectByName('hill')
 const tree=hill.getObjectByName('35 · Apple tree')
 const lawn=hill.getObjectByName('34 · Orchard lawn')
 const skin=paintedSurface()
 const smooth=x=>T.MathUtils.smoothstep(x,0,1)
 const fruit=hill.children.filter(o=>o.name.startsWith('35 · Orchard fruit')).map(o=>{
  const shade=shadow(hill,0,0,17,22)
  shade.material=shade.material.clone()
  shade.visible=false
  o.material=skin
  return {o,shade,original:o.geometry.clone()}
 })
 let anchor,stroke,lastEvent=-Infinity,falling=null,elapsed=0,direction=1
 function setStyle(style='A',models={}){
  falling=anchor=stroke=null
  orchardShake.value=0
  for(const f of fruit){
   const {o,shade}=f
   const part=models[style]?.find(p=>p[0]===o.name)
   o.geometry.dispose()
   const g=o.geometry=part?blenderGeometry('hill',part):f.original.clone()
   const {position,color}=g.attributes
   const body=new T.Box3(),v=new V()
   for(let i=0;i<position.count;i++){
    if(color.getX(i)>.94)body.expandByPoint(v.fromBufferAttribute(position,i))
   }
   const home=f.home=body.getCenter(new V())
   f.base=home.y-body.min.y
   // Subtle variation in the ivory skin, with cool shadows below the leaf.
   for(let i=0;i<position.count;i++){
    if(color.getX(i)<.94)continue
    v.fromBufferAttribute(position,i).sub(home).divideScalar(f.base)
    const fleck=.5+.5*Math.sin(v.x*7+v.z*5)*Math.cos(v.y*6+v.z*3)
    const under=smooth(.46-v.y*.65),blush=style==='B'?smooth(.45+v.x*.54)*.19:0
    const spot=style==='C'?.025:.075*fleck
    color.setXYZ(i,1-.09*under-spot,.99-.13*under-spot-blush,.94-.17*under-spot-blush*.8)
   }
   g.translate(-home.x,-home.y,-home.z)
   o.position.copy(home)
   o.rotation.z=0
   shade.visible=false
   f.rest=null
  }
 }
 setStyle()
 function pointer(x,y,now){
  if(reduced.matches||falling)return
  if(((x-1125)/61)**2+((y-311)/45)**2>1){
   anchor=stroke=null
   return
  }
  const p=new T.Vector2(x,y)
  if(!anchor||now-lastEvent>340){anchor=p;stroke=null}
  lastEvent=now
  const vector=p.clone().sub(anchor)
  if(vector.length()<7)return
  vector.normalize()
  if(stroke&&stroke.dot(vector)<-.55){
   // Release the closest hanging apple. Ignore further movement until
   // the landing has finished, then require a fresh reversal.
   const dist=f=>Math.hypot(f.home.x+hill.position.x-x,
    496+(f.home.z+hill.position.z)*depth-f.home.y*Math.cos(pitch)-y)
   falling=fruit.filter(f=>f.rest===null).sort((a,b)=>dist(a)-dist(b))[0]
   elapsed=0
   direction=Math.sign(vector.x||vector.y)
   anchor=stroke=null
  }else{
   stroke=vector
   anchor=p
  }
 }
 function landBelow(f){
  const {o,shade,base}=f
  // Land on the open front of the bank, clear of the shrubs. Moving
  // toward the camera in depth keeps the drop vertical in projection.
  const point=o.getWorldPosition(new V())
  const edge={0:71,1:65,2:56,4:36,5:45}
  f.landingZ=Z(370)-hill.position.z+edge[o.name.split(' ').pop()]
  point.z=hill.position.z+f.landingZ
  const ray=new T.Raycaster(point,new V(0,-1,0))
  const hit=ray.intersectObject(lawn,false)[0]
  const y=hit?hit.point.y-hill.position.y:3
  shade.position.set(o.position.x,y+.12,f.landingZ)
  shade.visible=true
  f.rest=y+base-.25
 }
 function update(dt,time){
  if(falling)elapsed+=dt
  orchardShake.value=falling?direction*3.8*Math.sin(18*elapsed)*Math.exp(-5*elapsed):0
  const uniforms=tree.material.uniforms,plant=uniforms?.plant?.value
  for(const f of fruit){
   const {o,home,shade}=f
   if(f===falling&&elapsed>=.16){
    if(f.rest===null)landBelow(f)
    o.position.y=Math.max(f.rest,home.y-158*(elapsed-.16)**2)
    const progress=(home.y-o.position.y)/(home.y-f.rest)
    o.position.z=T.MathUtils.lerp(home.z,f.landingZ,progress)
    shade.material.opacity=.8*(1-smooth((o.position.y-f.rest)/20))
    if(o.position.y===f.rest)falling=null
   }else if(f.rest===null&&plant){
    const wave=Math.sin(time*.82-plant.w*.48)+.22*Math.sin(time*1.69-plant.w*.31)
    const sway=1.13*wave*plant.z+orchardShake.value+uniforms.bend.value
    // Follow the attachment point on the moving spur until release.
    const y=(home.y+f.base*1.55-plant.y)/plant.z
    o.position.x=home.x+sway*smooth((y-19)/91)*smooth(time)
    o.position.y=home.y+.025*(home.x-plant.x)*smooth((y-35)/40)*Math.sin(time*.99+y*.031-plant.w*.6)*smooth(time)
   }
  }
 }
 function reduceMotion(){
  anchor=stroke=null
  update(2,0)
  orchardShake.value=0
 }
 return {pointer,update,reduceMotion,setStyle}
}
