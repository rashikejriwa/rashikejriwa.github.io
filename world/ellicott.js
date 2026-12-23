// Seven clearly visible blooms take turns across the bed. The odd count
// swaps dips and wiggles on the next pass. One uniform selects a
// single stem, with pitch and roll in radians. Zero means the whole bed rests.
const susanOrder=[11,9,10,8,5,7,2]
const susanGesture={value:new V()}
function animateSusans(seconds){
 const pair=Math.floor(seconds/7.6)
 const t=seconds%7.6
 const pose=susanGesture.value
 pose.set(0,0,0)
 if(t>=.6&&t<2.9){
  const u=(t-.6)/2.3
  const dip=Math.sin(Math.PI*u)**2
  pose.set(1+(2*pair)%susanOrder.length,.32*dip,.061*dip)
 }else if(t>=4.3&&t<6.2){
  const u=(t-4.3)/1.9
  const wiggle=Math.sin(2*Math.PI*u)*Math.sin(Math.PI*u)**2
  pose.set(1+(2*pair+1)%susanOrder.length,0,.148*wiggle)
 }
}

function rigSusans({name,geometry:g}){
 if(!name.includes('Black-eyed Susans'))return false
 // ellicott.py builds each stem as one beam, two leaves, eleven petals
 // and a center. Rotate all of them together around the bottom of the beam.
 const stride=8+14*114, p=g.attributes.position
 if(p.count!==12*stride)return false
 const rig=new Float32Array(p.count*4)
 for(const [slot,index] of susanOrder.entries()){
  const start=index*stride
  const box=new T.Box3(),v=new V()
  for(let i=start;i<start+8;i++)box.expandByPoint(v.fromBufferAttribute(p,i))
  const root=box.getCenter(v)
  root.y=box.min.y
  for(let i=start;i<start+stride;i++){
   root.toArray(rig,4*i)
   rig[4*i+3]=slot+1
  }
 }
 g.setAttribute('stem',new T.BufferAttribute(rig,4))
 return true
}

const susanShader=`
#ifdef FLOWERS
uniform vec3 gesture;
attribute vec4 stem;
vec3 susanPose(vec3 p){
 if(stem.w==0.||stem.w!=gesture.x)return p;
 vec3 d=p-stem.xyz;
 float a=gesture.y,b=gesture.z;
 d.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*d.yz;
 d.xy=mat2(cos(b),sin(b),-sin(b),cos(b))*d.xy;
 return stem.xyz+d;
}
#endif`

// File-safe web export generated from the evaluated Blender meshes.
// Each vertex uses 3 signed shorts for XYZ, 3 normal bytes and 3 sRGB bytes.
// Match the orthographic Cycles camera in modeling/ellicott.py.
// Blender (X,Y,Z) maps to Three (X,Z,-Y). UVs live on the original meshes.
const bakedCamera = new T.OrthographicCamera(-161.5,161.5,113.05,-113.05,1,1500)
bakedCamera.position.set(0,220,550)
bakedCamera.lookAt(10,53,8)
bakedCamera.updateMatrixWorld()
const bakedElevation = Math.atan2(167,Math.hypot(542,10))
const bakedYaw = Math.atan2(10,542)
function aimEllicott(elevation) {
  ellicottModel.rotation.set(bakedElevation-elevation,bakedYaw,0,'XYZ')
}

function mountEllicott(parent) {
  const model = group(parent, 0, 1, 0)
  model.name = 'Ellicott City'
  const bytes = str => Uint8Array.from(atob(str), ch => ch.charCodeAt(0))
  const surface = paintedSurface()
  const sample = new T.Vector3()
  for (const [name, packed, triangles] of ellicottMeshes) {
    const view = new DataView(bytes(packed).buffer)
    const count = view.byteLength / 12
    const xyz = new Float32Array(count*3)
    const uv = new Float32Array(count*2)
    const normals = new Int8Array(count*3)
    const bulbs = new Uint8Array(count)
    const colors = new Float32Array(count*3)
    const tint = new T.Color()
    for (let i=0; i<count; i++) {
      const b=i*12
      for (let j=0;j<3;j++) {
        xyz[i*3+j]=view.getInt16(b+2*j,true)/128
        normals[i*3+j]=view.getInt8(b+6+j)
      }
      sample.fromArray(xyz,i*3).project(bakedCamera)
      uv[2*i]=sample.x*.5+.5
      uv[2*i+1]=sample.y*.5+.5
      const rgb=view.getUint32(b+8)&0xffffff
      bulbs[i]=Math.round(255*lampStrength(name,'ellicott',rgb))
      tint.setRGB(view.getUint8(b+9)/255,view.getUint8(b+10)/255,view.getUint8(b+11)/255,T.SRGBColorSpace)
      tint.toArray(colors,i*3)
    }
    const geometry=new T.BufferGeometry()
    geometry.setAttribute('uv',new T.BufferAttribute(uv,2))
    geometry.setAttribute('position',new T.BufferAttribute(xyz,3))
    geometry.setAttribute('normal',new T.BufferAttribute(normals,3,true))
    geometry.setAttribute('bulb',new T.BufferAttribute(bulbs,1,true))
    geometry.setAttribute('color',new T.BufferAttribute(colors,3))
    geometry.setIndex(new T.BufferAttribute(new Uint16Array(bytes(triangles).buffer),1))
    const obj=new T.Mesh(geometry,surface)
    obj.name=name
    obj.castShadow=obj.receiveShadow=true
    model.add(obj)
  }
  // Keep the lit material as a fallback until the texture has decoded.
  loadLighting('ellicott',()=>[ellicottLight,ellicottClean],(texture,clean)=>{
    texture.colorSpace=T.SRGBColorSpace
    texture.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy())
    const baked=new T.ShaderMaterial({
      uniforms:{
        night:nightMode,palette:portfolioPalette,gesture:susanGesture,
        fullView:{value:texture},
        detail:{value:clean},
        hasDetail:{value:1}
      },
      vertexShader:`
        ${lampVertex}
        ${susanShader}
        ${plantingShader}
        varying vec3 localPoint;
        varying vec2 cameraUV;
        varying float heightAboveGround;
        void main(){
          localPoint=position;lit=bulb;cameraUV=uv;
          heightAboveGround=position.y;
          vec3 p=position;
          #ifdef PLANTING
          p=gardenPose(p);
          #endif
          #ifdef FLOWERS
          p=susanPose(position);
          #endif
          gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        }`,
      fragmentShader:`
        varying vec2 cameraUV;
        varying float heightAboveGround;
        ${portfolioGrade}
        ${nightShader}
        uniform sampler2D fullView,detail;
        uniform float hasDetail;
        void main(){
          // Exclude the portion of each garden mound beneath the studio floor.
          if(heightAboveGround<-.2) discard;
          vec3 shaded=texture2D(fullView,cameraUV).rgb;
          vec2 crop=(cameraUV-vec2(.125,0.))/vec2(.375,.5);
          vec2 edge=min(crop,1.-crop);
          float weight=hasDetail*smoothstep(0.,.055,min(edge.x,edge.y));
          shaded=mix(shaded,texture2D(detail,crop).rgb,weight);
          // Zero alpha marks pre-lit fragments in the WebGL2 offscreen pass.
          gl_FragColor=vec4(evening(swatch(shaded)),${renderer.capabilities.isWebGL2?'0.':'1.'});
          #include <colorspace_fragment>
        }`
    })
    const enamel=new T.MeshStandardMaterial({vertexColors:true,roughness:.44,side:T.DoubleSide})
    const paper=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide})
    // The animated door and card bypass the cottage lighting texture.
    model.userData.lightMail=night=>{
      if(night){
        enamel.color.setRGB(.065,.09,.165)
        paper.color.setRGB(.51,.44,.37)
      }else{
        enamel.color.setScalar(1)
        paper.color.setScalar(1)
      }
      enamel.roughness=night?.84:.44
    }
    model.userData.lightMail(nightMode.value)
    const flowers=new T.ShaderMaterial({uniforms:baked.uniforms,defines:{FLOWERS:1},
      vertexShader:baked.vertexShader,fragmentShader:baked.fragmentShader})
    const garden=gardenMaterials(baked)
    for(const piece of model.children){
      const n=parseInt(piece.name)
      piece.material=n===9?enamel:n===10||n===11||piece.name==='Maryland'?paper:
        rigSusans(piece)?flowers:garden(piece)
    }
    clean.colorSpace=T.SRGBColorSpace
    surface.dispose()
    model.userData.baked=baked
  })
  return model
}

