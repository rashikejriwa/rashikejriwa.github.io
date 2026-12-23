// Ground coordinates follow the approved 1586 x 992 artboard. All models use Y up.
const T=THREE,V=T.Vector3,scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,1,9000)
const canvas=document.querySelector('canvas'),renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
const pitch=.263, depth=Math.sin(pitch),Z=y=>(y-496)/depth
// Every region has a dedicated Cycles camera and an independently editable set.
const root=new T.Group()
scene.add(root)
const sun=new T.DirectionalLight(0xffe7c9,2.57)
sun.position.set(-760,1250,970)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
renderer.shadowMap.needsUpdate=true
sun.castShadow=true
sun.target.position.set(795,0,110)
sun.position.add(sun.target.position)
scene.add(sun.target)
Object.assign(sun.shadow.camera,{left:-1900,right:1900,top:1850,bottom:-1850,near:20,far:3900})
sun.shadow.mapSize.set(3072,3072);sun.shadow.normalBias=.85;sun.shadow.bias=-.00012
sun.shadow.radius=2
scene.add(sun,new T.HemisphereLight(0xfff8ec,0xecd0af,1.75))
const materials=new Map()
function group(p,x=0,y=0,z=0){let g=new T.Group();p.add(g);g.position.set(x,y,z);return g}
function ground(x,y){return group(root,x,0,Z(y))}
function mesh(p,c,g,x,y,z,w=1,h=1,d=1){
 if(typeof c==='number'){if(!materials.has(c))materials.set(c,new T.MeshStandardMaterial({color:c,roughness:.78}));c=materials.get(c)}
 let m=new T.Mesh(g,c);m.receiveShadow=m.castShadow=!c.transparent;p.add(m);m.position.set(x,y,z);m.scale.set(w,h,d);return m
}
function paint(w,h,fn){let a=document.createElement('canvas');a.width=w;a.height=h;fn(a.getContext('2d'),w,h);let tex=new T.CanvasTexture(a);tex.colorSpace=T.SRGBColorSpace;return new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false})}
const plane=new T.PlaneGeometry()
let smudge=paint(128,128,a=>{let g=a.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'#582e12a0');g.addColorStop(.65,'#6f442546');g.addColorStop(1,'#78471100');a.fillStyle=g;a.fillRect(0,0,128,128)})
function shadow(p,x,z,w,d,y=-4){let o=mesh(p,smudge,plane,x,y,z,w,d,1);o.rotation.x=-Math.PI/2;return o}

// B's layered canopies and paired tulip petals share a clock. Deform only
// after projecting the Cycles lighting so the original shading travels too.
const orchardShake={value:0}
const visitor=new T.Vector2(-5000,-5000)
const treeSprings=[]
const restaurantLight={value:new T.Vector2(570,0)}
function gardenResponse(dt,reset=false){
 const light=restaurantLight.value
 const near=visitor.x>451&&visitor.x<680&&visitor.y>580&&visitor.y<694
 if(near)light.x+=light.y<.015?visitor.x-light.x:(visitor.x-light.x)*(1-Math.exp(-15*dt))
 light.y=reset?0:light.y+((near?1:0)-light.y)*(1-Math.exp(-8*dt))
 for(const tree of treeSprings){
  const x=(tree.x-visitor.x)/tree.radius,y=(tree.y-visitor.y)/tree.radius
  const distance=x*x+y*y
  const goal=distance<1?(x+.12)*(1-distance)**2*10:0
  // The trunk stays planted. The crown follows and gently settles.
  const gap=tree.bend.value-goal
  const wave=11*dt,decay=Math.exp(-7*dt)
  const rate=(tree.velocity+7*gap)/11
  tree.bend.value=reset?0:goal+decay*(gap*Math.cos(wave)+rate*Math.sin(wave))
  tree.velocity=reset?0:decay*(tree.velocity*Math.cos(wave)-(11*gap+7*rate)*Math.sin(wave))
 }
}
const gardenTime={value:0}
const plantingShader=`
#ifdef PLANTING
 uniform float gardenTime, shake, bend;
 uniform vec4 plant;
 vec3 gardenPose(vec3 p){
  float strength=smoothstep(0.,1.,gardenTime);
  float phase=plant.w;
  vec2 d=p.xy-plant.xy;
  if(plant.z<0.){
   float t=mod(gardenTime-phase,13.7);
   float nod=smoothstep(0.,1.05,t)-smoothstep(1.05,2.48,t);
   float a=.145*nod*strength*sign(-plant.z-1.5);
   p.xy+=mat2(cos(a),sin(a),-sin(a),cos(a))*d-d;
   p.y-=.087*nod*strength*d.y;
  }else{
   float y=d.y/plant.z;
   float wave=sin(gardenTime*.82-phase*.48)+.22*sin(gardenTime*1.69-phase*.31);
   p.x+=(1.13*wave*plant.z+shake+bend)*smoothstep(19.,110.,y)*strength;
   p.y+=.025*d.x*smoothstep(35.,75.,y)*sin(gardenTime*.99+y*.031-phase*.6)*strength;
  }
  return p;
 }
#endif`
// One recessed lamp for each tree. Reuse the actual Blender fixture from
// Lombard Street, including its brass rim and separate lens material.
const treeLights=new Map()
const treePattern=/ · (Maple|Rear canopy|Side garden|Kiin shade tree|Apple tree|Hilltop maple|Windswept cypress)$/
function placeTreeLights(){
 const source=root.getObjectByName('39 · Garden uplight 2')
 if(!source)return
 const housing=source.geometry.clone()
 housing.computeBoundingBox()
 const lens=housing.boundingBox.getCenter(new V())
 lens.y=housing.boundingBox.max.y
 housing.translate(-lens.x,-lens.y,-lens.z)
 const fixture=new T.ShaderMaterial({
  uniforms:{night:nightMode},
  vertexShader:`
    attribute float bulb;
    varying float lens;
    void main(){
     lens=bulb;
     gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    }`,
  fragmentShader:`
    uniform bool night;
    varying float lens;
    void main(){
     if(!night)discard;
     gl_FragColor=vec4(mix(vec3(.048,.029,.012),vec3(1.,.71,.28),lens),0.);
     #include <colorspace_fragment>
    }`
 })
 const trees=[]
 root.traverse(o=>{if(o.isMesh&&treePattern.test(o.name))trees.push(o)})
 for(const o of trees){
  const g=o.geometry
  g.computeBoundingBox()
  const box=g.boundingBox,h=box.max.y-box.min.y
  const target=box.getCenter(new V())
  target.y=box.min.y+h*.65
  const apple=o.name==='35 · Apple tree'
  const origin=lens.clone()
  if(!apple){
   // Measure the trunk at ground level so off-center crowns stay attached.
   const p=g.attributes.position
   const foot=new T.Box3()
   for(let j=0;j<p.count;j++)if(p.getY(j)<box.min.y+1)foot.expandByPoint(new V().fromBufferAttribute(p,j))
   foot.getCenter(origin)
   const size=T.MathUtils.clamp(h/104,.62,1)
   origin.z+=h*.28
   origin.y=box.min.y+5*size
   const lamp=mesh(o.parent,fixture,housing,...origin.toArray(),size,size,size)
   lamp.name='Uplight · '+o.name
   lamp.castShadow=lamp.receiveShadow=false
  }
  treeLights.set(o.name,{origin,target,width:box.max.x-box.min.x})
 }
}
function gardenMaterials(base){
 const cache=new Map()
 let bud=0
 return o=>{
  // The emblem uses the same pivot, size and phase as its parent tree.
  const key=(o.name==='35 · Apple emblem'||o.name==='35 · Orchard branches')?'35 · Apple tree':o.name
  if(cache.has(key))return cache.get(key)
  const isBud=key.startsWith('Tulip ·')
  if(!isBud&&!treePattern.test(key))return base
  const g=o.geometry
  g.computeBoundingBox()
  const box=g.boundingBox,center=box.getCenter(new V())
  const plant=new T.Vector4()
  if(isBud){
   const i=bud++
   plant.set(center.x,box.min.y,i%2?-1:-2,(3.73*i+Math.abs(o.parent.position.x)*.021)%13.7)
  }else{
   const height=box.max.y-box.min.y
   // The first ring of the trunk sits at the planted origin.
   const x=g.attributes.position.getX(0)
   plant.set(x,box.min.y,height/109,Math.abs(x)*.039)
  }
  const bend={value:0}
  if(!isBud){
   const point=o.localToWorld(center.clone())
   treeSprings.push({bend,velocity:0,x:point.x,y:496+depth*point.z-Math.cos(pitch)*point.y-plant.z*17,
     radius:Math.max(39,plant.z*76)})
  }
  const mat=new T.ShaderMaterial({uniforms:{...base.uniforms,gardenTime,bend,shake:key==='35 · Apple tree'?orchardShake:{value:0},plant:{value:plant}},
    defines:{...base.defines,PLANTING:1},vertexShader:base.vertexShader,fragmentShader:base.fragmentShader})
  const light=treeLights.get(key)
  if(light){
   mat.defines.TREE_LIGHT=1
   mat.uniforms.treeLamp={value:light.origin}
   mat.uniforms.treeAim={value:light.target}
   mat.uniforms.treeWidth={value:light.width}
   mat.uniforms.treePower={value:key==='35 · Apple tree'?1:.52}
  }
  cache.set(key,mat)
  return mat
 }
}

// All seven sets use the same linear vertex paint and display palette.
function paintedSurface(){
 return new T.MeshStandardMaterial({vertexColors:true,roughness:.66})
}
const nightMode={value:false}
const railInk=new T.MeshBasicMaterial({color:0x191814})
// Tag actual window glass and lamp materials before the Cycles texture
// replaces the Blender paint. Only the inset lenses emit light on the bridge.
function lampStrength(name,region,paint){
 if(region==='hill')return name.includes('Garden uplight')&&paint===0xffdfa1?1:0
 if(region==='bridge')return paint===0xffdfa1?.86:0
 if(name.startsWith('15 · Boiler house shoulders')&&paint===0x482c21)return .25
 if(name.includes('Transamerica Pyramid'))return paint===0xcfaa70?1:0
 if(region==='car'){
  if(name.startsWith('Headlamp')&&paint===0xffd88a)return 1
  if(name.startsWith('Amber transoms'))return .93
  if(name.startsWith('Side glazing'))return .74
  if(name.startsWith('Glass glints'))return .85
  if(name.startsWith('Cab interior'))return .27
 }
 if(name==='64 · Printed eye')return paint===0xb7da2e?1:0
 if(region==='sf'&&!/sash|roundel/.test(name))return 0
 if(region==='pittsburgh'&&!/^(12|13|14|20) ·/.test(name))return 0
 if(region==='ellicott'&&!/^0[124] ·/.test(name))return 0
 if(!['sf','pittsburgh','ellicott'].includes(region))return 0
 if([0xffd88a,0xf68b33,0xdf964f,0xcb9017,0xd5803c,0xf3ad49,0xdd9135].includes(paint))return .84
 if([0xac663a,0xbd732d,0xc88b36,0xae692b,0xd98430].includes(paint))return .5
 return 0
}
const lampVertex='attribute float bulb; varying float lit;'
const nightShader=`
 #ifdef TREE_LIGHT
 uniform vec3 treeLamp,treeAim;
 uniform float treeWidth,treePower;
 varying vec3 localPoint;
 vec3 canopyLight(vec3 p,vec3 c){
   vec3 axis=treeAim-treeLamp;
   float t=dot(p-treeLamp,axis)/dot(axis,axis);
   float d=length(p-treeLamp-t*axis)/(3.+treeWidth*.42*max(t,0.));
   float light=exp(-d*d)*smoothstep(-.1,.24,t)*(1.-smoothstep(.88,1.64,t));
   return c*vec3(.84,.72,.43)*treePower*light;
 }
 #endif
 uniform bool night;
 varying float lit;
 vec3 evening(vec3 c){
   if(!night)return c;
   float l=dot(c,vec3(.21,.72,.07));
   vec3 moon=c*vec3(.061,.089,.177)+vec3(.008,.014,.038)*l;
   vec3 amber=vec3(1.,.32+.42*c.g,.045+.2*c.b);
   #ifdef TREE_LIGHT
    moon+=canopyLight(localPoint,c);
   #endif
   return mix(moon,amber,lit);
 }`
const portfolioPalette={value:4}
const portfolioGrade=`    uniform int palette;
    vec3 grade(vec3 source, int mode) {
      if(mode==0) return source;
      vec3 c=pow(max(source,vec3(0.)), vec3(1./2.2));
      float l=dot(c,vec3(.24,.66,.10));
      float greens=smoothstep(.0,.11,c.g-c.r+.035)*smoothstep(.025,.19,c.g-c.b);
      float blues=smoothstep(.01,.17,c.b-c.r);
      float clay=smoothstep(.055,.23,c.r-c.g);
      float gold=smoothstep(.13,.39,c.g-c.b)*smoothstep(.05,.19,c.r-c.b)*(1.-greens);
      float mid=4.*l*(1.-l);
      vec3 p;
      if(mode==1) {
        // Honey light with deeper leaf shadows and golden enamel.
        p=mix(vec3(l),c,1.30)+(l-.58)*.15;
        p+=vec3(.004,-.008,-.018)*mid+greens*vec3(-.072,-.032,.022);
        p+=gold*vec3(.046,.028,-.054)+blues*vec3(-.06,.018,.025);
      } else if(mode==2) {
        // Cool green, marine blue and apricot.
        p=mix(vec3(l),c,1.20)+(l-.55)*.18;
        p+=vec3(-.042,.003,.052)*mid;
        p+=greens*vec3(-.134,-.067,.094)+blues*vec3(-.096,-.019,.043);
        p+=clay*vec3(.065,-.023,-.026)+gold*vec3(.048,.024,-.078);
      } else {
        // Rose brick and olive foliage with warm plum shadows.
        p=mix(vec3(l),c,1.21)+(l-.61)*.19;
        p+=vec3(.008,-.019,-.031)*mid;
        p+=greens*vec3(-.06,-.081,.024)+clay*vec3(.013,-.036,-.037) - .092*clay*mid;
        p+=vec3(.043,-.006,.065)*(1.-smoothstep(.15,.58,l));
      }
      return mix(source,pow(clamp(p,0.,1.),vec3(2.2)),smoothstep(.05,.28,l));
    }
  
    vec3 swatch(vec3 source) {
      if (palette==4) {
        return .45*source + .40*grade(source,3) + .15*grade(source,1);
      }
      return grade(source,palette);
    }
`

// Scripts register their maps during parsing. Start as a group once the
// clean mailbox and chip passes are defined. Commit each pair atomically.
const lightJobs=new Map()
let worldVisible=false
function loadLighting(name,sources,apply){
 lightJobs.set(name,async()=>{
  const loader=new T.TextureLoader()
  const maps=await Promise.all(sources().map(url=>loader.loadAsync(url)))
  apply(...maps)
  if(worldVisible)redrawWhenReady()
 })
}
window.addEventListener('DOMContentLoaded',async()=>{
 placeTreeLights()
 const jobs=[]
 for(const name of document.getElementById('study')?['hill','sf']:['ellicott','bridge','pittsburgh','hill','sf','car','nvidia']){
  const job=lightJobs.get(name)
  if(job)jobs.push(job().catch(()=>console.warn('Using Blender paint for',name)))
  else console.warn('Missing lighting for',name)
 }
 lightJobs.clear()
 let timer
 await Promise.race([Promise.all(jobs),new Promise(resolve=>{timer=setTimeout(resolve,8000)})])
 clearTimeout(timer)
 worldVisible=true
 draw()
 canvas.setAttribute('aria-busy','false')
 document.body.classList.remove('loading')
 document.getElementById('loadingStatus')?.remove()
 motion.wake()
})
