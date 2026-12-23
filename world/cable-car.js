// Evaluated Blender geometry, including the cable car and raised lettering.
function blenderGeometry(region,[name,v,f,runs]){
 function decode(encoded,Type){
  const raw=atob(encoded), bytes=new Uint8Array(raw.length)
  for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i)
  return new Type(bytes.buffer)
 }
 const tint=new T.Color()

  const geo=new T.BufferGeometry()
  const xyz=Float32Array.from(decode(v,Int16Array),(x,i)=>x/(region==='car'&&i%3===2?16:32))
  geo.setAttribute('position',new T.BufferAttribute(xyz,3))
  geo.setIndex(new T.BufferAttribute(decode(f,xyz.length<196608?Uint16Array:Uint32Array),1))
  geo.computeVertexNormals()
  const colors=new Float32Array(xyz.length)
  const bulbs=new Uint8Array(xyz.length/3)
  let offset=0
  for(let i=0;i<runs.length;i+=2){
   tint.setHex(runs[i+1],T.SRGBColorSpace)
   const end=offset+3*runs[i]
   bulbs.fill(Math.round(255*lampStrength(name,region,runs[i+1])),offset/3,end/3)
   for(;offset<end;offset+=3)tint.toArray(colors,offset)
  }
  geo.setAttribute('bulb',new T.BufferAttribute(bulbs,1,true))
  geo.setAttribute('color',new T.BufferAttribute(colors,3))
 return geo
}
function mountBlender([region,cx,cy,parts]){
 const model=ground(cx,cy)
 model.name=region
 const surface=paintedSurface()
 for(const part of parts){
  const name=part[0],geo=blenderGeometry(region,part)
  const obj=mesh(model,surface,geo,0,0,0)
  obj.name=name
  obj.userData={region,assembly:name}
 }
}
