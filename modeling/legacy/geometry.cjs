// Evaluate the same procedural scene as the browser. No WebGL context is needed.
const fs=require('fs'), path=require('path')
const read=name=>fs.readFileSync(path.join(__dirname,'../world',name+'.js'),'utf8')
const THREE=require('../world/three.min.js')
const ctx={createRadialGradient:gradient,createLinearGradient:gradient,fillText(){},fillRect(){},scale(){},translate(){},beginPath(){},lineTo(){},closePath(){},clip(){}}
function gradient(){return {addColorStop(){}}}
const document={querySelector:()=>null,createElement:()=>({getContext:()=>ctx})}
const mountEllicott=()=>null
const data=eval(read('scene').replace(/renderer=new T.WebGLRenderer\(.*\)/,'renderer={shadowMap:{}}')+'\n'+read('places')+'\nroot.updateMatrixWorld(true);({root,carPose,railPaths})')
const geos={},objects=[]
data.root.traverse(m=>{
 if(!m.userData.region)return
 if(m.userData.text){
  objects.push({...m.userData,matrix:m.matrixWorld.elements})
  return
 }
 if(!m.isMesh)return
 const pane=m.material.userData.window
 if(m.material.transparent&&pane===undefined&&!m.userData.text)return
 const g=m.geometry,id=g.id
 if(!geos[id])geos[id]={kind:g.type,v:Array.from(g.attributes.position.array),f:g.index?Array.from(g.index.array):null}
 objects.push({...m.userData,id,pane,color:m.material.color.getHexString(),matrix:m.matrixWorld.elements})
})
process.stdout.write(JSON.stringify({geos,objects,carPose:data.carPose,rails:data.railPaths}))
