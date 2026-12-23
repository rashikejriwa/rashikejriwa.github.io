// The web exports have their Blender transforms applied. Reconstruct pivots in
// model space, leaving the original vertex coordinates intact for Cycles UVs.
const motion = (() => {
 const reduced=matchMedia('(prefers-reduced-motion: reduce)')
 const orchard=root.getObjectByName('35 · Orchard fruit 0')?makeOrchard(reduced):null
 const matrix=()=>new T.Matrix4()
 const translate=p=>matrix().makeTranslation(p.x,p.y,p.z)
 const yaw=a=>matrix().makeRotationY(a)
 const tilt=a=>matrix().makeRotationX(a)
 const around=(p,r)=>translate(p).multiply(r).multiply(translate(p.clone().negate()))
 const smooth=t=>{t=T.MathUtils.clamp(t,0,1);return t*t*(3-2*t)}
 function apply(parts,m){
  for(const o of parts){
   o.matrixAutoUpdate=false
   o.matrix.copy(m)
   o.matrixWorldNeedsUpdate=true
  }
 }

 const mail=ellicottModel.children
 const flap=mail.filter(o=>o.name.startsWith('09 ·'))
 const card=mail.filter(o=>/^(10 ·|11 ·|Maryland)/.test(o.name))
 const box=(y,z)=>new V(0,z,-y).multiplyScalar(.95).applyAxisAngle(new V(0,1,0),-.51).add(new V(-30,0,113))
 const hinge=box(-25,32), paper=box(-32,37.4)
 let progress=0,hover='',attention=0
 function letter(t){
  const open=smooth(t/.48), slide=smooth((t-.32)/.32), lift=smooth((t-.49)/.51)
  apply(flap,around(hinge,yaw(-.51).multiply(tilt((open-1)*1.94)).multiply(yaw(.51))))
  const size=slide*(1+lift*(active==='mail'?.55:active==='md'?1.15:3.2))
  for(const o of card)o.visible=size>.01
  const offset=new V(-6*slide+12*lift,7*slide+(active==='mail'?39:69)*lift,15*slide+34*lift)
  const turn=yaw(.36*lift).multiply(tilt(.14*lift)).scale(new V(size,size,size))
  apply(card,translate(offset).multiply(around(paper,turn)))
 }

 // Sample the center of each pair of Blender rail rings, then parameterize
 // by visible distance so the car keeps an even speed through the bends.
 const tram=root.getObjectByName('car')
 const rails=tram.children.filter(o=>o.name.startsWith('50 · Ink rail'))
 const coach=tram.children.filter(o=>!rails.includes(o))
 const route=[]
 for(let i=0;i<rails[0].geometry.attributes.position.count;i+=16){
  const p=new V()
  for(const rail of rails)for(let j=0;j<16;j++)
   p.add(new V().fromBufferAttribute(rail.geometry.attributes.position,i+j))
  p.multiplyScalar(1/32).add(tram.position)
  const prev=route.at(-1)
  p.distance=prev?prev.distance+Math.hypot(p.x-prev.x,(p.z-prev.z)*depth):0
  route.push(p)
 }
 const start=route[33].distance,end=route[254].distance
 const origin=stop.position.clone(), heading=Math.atan2(-21,53/depth)
 const phase=Math.acos(1-2*(route[120].distance-start)/(end-start))
 let travel=0
 function ride(seconds){
  const d=start+(end-start)*(.5-.5*Math.cos(phase+seconds*Math.PI/22))
  const i=route.findIndex(p=>p.distance>=d),a=route[i-1],b=route[i]
  const p=a.clone().lerp(b,(d-a.distance)/(b.distance-a.distance))
  // Smooth out the small direction changes between quantized rail segments.
  const tangent=j=>route[j+2].clone().sub(route[j-2]).normalize()
  const dir=tangent(i-1).lerp(tangent(i),(d-a.distance)/(b.distance-a.distance))
  const angle=Math.atan2(dir.x,dir.z)-heading
  stop.position.copy(p)
  stop.rotation.y=angle
  const delta=p.clone().sub(origin)
  apply(coach,translate(delta).multiply(around(origin.clone().sub(tram.position),yaw(angle))))
  chapters.car[1]=p.x
  chapters.car[2]=496+p.z*depth-26
 }

 const chip=root.getObjectByName('nvidia')
 function robot(name,x,y,turn,scale,seated){
  const parts=chip.children.filter(o=>o.name.startsWith(name+' ·'))
  const index=o=>Number(o.name.split('.')[1]||0)
  const head=parts.filter(o=>/Shell|Face/.test(o.name) ||
    (/Actuators/.test(o.name)&&index(o)>=23)||(/Pivots/.test(o.name)&&index(o)>=40))
  const pivot=(u,v,h)=>new V(u,h-(seated?151:0),-v).multiplyScalar(scale)
   .applyMatrix4(yaw(turn)).add(new V(x,20,Z(y))).sub(chip.position)
  const neck=pivot(0,-12,428)
  const legs=[0,1].map(side=>parts.filter(o=>{
   const n=index(o)
   return /Actuators/.test(o.name)?n>=9*side&&n<9*side+7:
    /Pivots/.test(o.name)&&n>=15*side&&n<15*side+9
  }))
  const shoes=legs.map((leg,i)=>leg.filter(o=>/Actuators/.test(o.name)&&index(o)-9*i<2))
  const torso=parts.filter(o=>!head.includes(o)&&!legs.some(leg=>leg.includes(o)))
  const roll=a=>matrix().makeRotationZ(a)
  const hip=pivot(0,0,205)
  const base=pivot(0,0,seated?151:0)
  // Local contact shadow follows the feet on the chip's top face.
  const contact=shadow(chip,base.x,base.z,37,56,20.12)
  contact.material=smudge.clone()
  contact.material.color.setHex(0x261914)
  const pi=Math.PI
  return (t,gain)=>{
   // Short bouts of steps, followed by a listening pause. Head movements
   // start just before the hips shift and settle after the last step.
   const cycle=t%15
   const hold=(a,b,d=.27)=>smooth((cycle-a)/d)-smooth((cycle-b)/d)
   const look=seated?hold(2.6,4.7)-hold(8.3,10.6):hold(.36,3.9)-hold(6.4,10.9)
   const listen=seated?hold(5.4,6.6)+hold(11.8,12.7):hold(4.5,5.35)+hold(11.6,13.3)
   const glance=.25*look+gain*(seated?.16:-.16)
   const nod=.22*listen+.075*gain
   const rootPose=matrix()
   let lean=0,step=0,stride=0,reach=0,footGap=0
   if(seated){
    lean=.065*look-.09*listen
    rootPose.copy(around(hip,tilt(.12*listen)))
   }else{
    const out=T.MathUtils.clamp((cycle-.95)/2.64,0,1)
    const back=T.MathUtils.clamp((cycle-7.1)/2.88,0,1)
    const walk=u=>u-Math.sin(16*pi*u)/(16*pi)
    const x=29*(walk(out)-walk(back))
    const walking=back>0?back:out
    step=walking*8*pi
    stride=back>0?-1:1
    const steps=8*walk(walking)
    footGap=(1-Math.abs(steps%2-1))*29/8
    reach=hold(.35,13.9,.55)
    const weight=Math.sin(step)*stride
    rootPose.copy(translate(new V(x,-.75*weight*weight,0)))
    lean=.108*weight+.045*listen
    contact.position.x=base.x+x
   }
   const body=rootPose.clone().multiply(around(hip,roll(lean)))
   apply(torso,body)
   apply(head,body.clone().multiply(around(neck,roll(-.67*lean+.13*listen).multiply(yaw(glance+turn))
    .multiply(tilt(nod)).multiply(yaw(-turn)))))
   legs.forEach((leg,i)=>{
    const sign=i?1:-1
    const joint=pivot(sign*103,0,205)
    let kick=0,spread=0,lift=0
    if(seated){
     kick=sign*(.11+.055*gain)*Math.sin(t*3.9)*hold(1,13,.6)+.16*listen
    }else{
     // Unfold the already raised foot from the modeled marching pose.
     kick=i?0:.93*reach
     const swing=Math.max(0,stride*sign*Math.sin(step))
     spread=sign*Math.asin(footGap/(160*scale))
     lift=2.25*swing+.75*Math.sin(step)**2-160*scale*(1-Math.cos(spread))
    }
    const pose=roll(spread).multiply(yaw(turn)).multiply(tilt(kick)).multiply(yaw(-turn))
    const limb=rootPose.clone().multiply(translate(new V(0,lift,0))).multiply(around(joint,pose))
    apply(leg,limb)
    if(!seated&&spread){
     // Counter-rotate the soles about their ankle after the hip swing.
     const ankle=pivot(sign*103,0,45).applyMatrix4(rootPose)
     ankle.x+=sign*footGap
     ankle.y+=.75*Math.sin(step)**2+2.25*Math.max(0,stride*sign*Math.sin(step))
     apply(shoes[i],around(ankle,roll(-spread)).multiply(limb))
    }
   })
  }
 }
 const newton=robot('Newton',1224,839,-.58,.070,false)
 const pip=robot('Pip',1315,877.2,.25,.074,true)
 let last=0,time=0,request=0
 function frame(now){
  request=0
  const dt=last?Math.min((now-last)/1000,.08):0
  const target=hover==='mail'||active==='mail'?1:0
  if(last&&dt<1/32&&target===progress&&!reduced.matches){wake();return}
  last=now
  progress=reduced.matches?target:T.MathUtils.clamp(progress+(target?1:-1)*dt/.84,0,1)
  letter(progress)
  if(!reduced.matches){
   time+=dt
   gardenTime.value=time
   gardenResponse(dt)
   orchard?.update(dt,time)
   animateSusans(time)
   attention+=((hover==='nv'?1:0)-attention)*(1-Math.exp(-6*dt))
   newton(time,attention);pip(time,attention)
   if(active!=='car'&&hover!=='car'){travel+=dt;ride(travel)}
   wake()
  }
  drawStill()
 }
 function wake(){if(worldVisible&&!request&&!document.hidden)request=requestAnimationFrame(frame)}
 document.addEventListener('visibilitychange',()=>{last=0;wake()})
 reduced.addEventListener('change',()=>{last=0;time=0;gardenTime.value=0;gardenResponse(0,true);orchard?.reduceMotion();animateSusans(0);newton(0,0);pip(0,0);wake()})
 return {
  wake,orchard,
  sync(){
   if(active==='mail')progress=1
   else if(reduced.matches)progress=hover==='mail'?1:0
   letter(progress)
  },
  hover(id){if(id!==hover){hover=id;wake()}},
  get progress(){return progress}
 }
})()
