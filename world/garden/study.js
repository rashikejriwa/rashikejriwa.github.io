// Study only. Reuse the cottage and the ortho projection of ellicott.blend.
const T=THREE,V=T.Vector3
const camera=new T.OrthographicCamera(-161.5,161.5,113.05,-113.05,1,1500)
camera.position.set(0,220,550)
camera.lookAt(10,53,8)
camera.updateMatrixWorld()
const articles=[...document.querySelectorAll('article')]
const studies=[], play=document.querySelector('#play'), compare=document.querySelector('#compare')
const clock={value:0}
let paused=matchMedia('(prefers-reduced-motion: reduce)').matches, focused=-1
function decode([name,vertices,faces],stride=6){
 const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
 const packed=new DataView(bytes(vertices).buffer)
 const g=new T.BufferGeometry()
 const pos=new Float32Array(packed.byteLength/stride*3)
 for(let i=0;i<pos.length;i++)pos[i]=packed.getInt16(Math.floor(i/3)*stride+i%3*2,true)/128
 g.setAttribute('position',new T.BufferAttribute(pos,3))
 g.setIndex(new T.BufferAttribute(new Uint16Array(bytes(faces).buffer),1))
 return {name,g}
}
const house=ellicottMeshes.filter(([n])=>parseInt(n)<=8||[12,18].includes(parseInt(n))).map(p=>decode(p,12))
function mountGarden(style,parts){
 const canvas=articles[style].querySelector('canvas')
 const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
 const scene=new T.Scene()
 const map=new T.TextureLoader().load('garden/'+style+'.png',()=>{study.ready=true;draw()})
 map.colorSpace=T.SRGBColorSpace
 const study={scene,renderer,ready:false}
 studies.push(study)
 for(const {name,g} of [...house,...parts.map(p=>decode(p))]){
  const tree=name.startsWith('Crown'),bud=name.startsWith('Bud')
  const index=Number(name.split(' ')[1])||0
  const scale=tree?[1.18,.82,.69][index]:1
  const anchor=tree?[-71,48,74][index]:0
  const uniforms={map:{value:map},clock,index:{value:index},scale:{value:scale},anchor:{value:anchor}}
  if(bud){
   g.computeBoundingBox()
   uniforms.anchor.value=g.boundingBox.getCenter(new V()).x
   uniforms.scale.value=g.boundingBox.min.y
  }
  const mat=new T.ShaderMaterial({uniforms,defines:{TREE:tree?1:0,BUD:bud?1:0,STYLE:style},
   vertexShader:`
   varying vec2 uvBake;
   varying float h;
   uniform float clock,index,scale,anchor;
   void main(){
    vec3 p=position;
    vec4 original=projectionMatrix*modelViewMatrix*vec4(p,1.);
    uvBake=.5+.5*original.xy;
    h=p.y;
    #if TREE
     float y=p.y/scale;
     float dx=(p.x-anchor)/scale;
     float wave=sin(clock*.82-index*.48)+.22*sin(clock*1.69-index*.31);
     float bend=smoothstep(19.,110.,y);
     #if STYLE==0
      p.x+=1.65*wave*scale*bend;
      p.y-=.012*dx*wave*scale*bend;
     #elif STYLE==3
      float angle=.017*wave*smoothstep(0.,38.,y);
      p.xy=vec2(anchor,0.)+scale*mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*vec2(dx,y);
     #elif STYLE==1
      p.x+=1.13*wave*scale*bend;
      p.y+=.025*dx*scale*smoothstep(35.,75.,y)*sin(clock*.99+y*.031-index*.6);
     #else
      float gust=pow(.5+.5*sin(clock*.82),2.);
      p.x+=bend*scale*(1.32*wave+gust*.84*sin(clock*2.6+dx*.07));
      p.y+=bend*scale*.75*gust*sin(clock*2.65+dx*.065+y*.052);
     #endif
    #elif BUD
     float f=mod(clock-index*3.73,13.7);
     float nod=smoothstep(0.,1.05,f)-smoothstep(1.05,2.48,f);
     vec2 d=p.xy-vec2(anchor,scale);
     float angle=nod*.145*(mod(index,2.)==0.?1.:-1.);
     p.xy+=mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*d-d;
     p.y-=.087*nod*d.y;
    #endif
    gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
   }`,
   fragmentShader:`
   uniform sampler2D map;
   varying vec2 uvBake;
   varying float h;
   void main(){
    if(h<-.2)discard;
    gl_FragColor=vec4(texture2D(map,uvBake).rgb,1.);
    #include <colorspace_fragment>
   }`})
  scene.add(new T.Mesh(g,mat))
 }
 canvas.onclick=()=>focusStudy(focused===style?-1:style)
 canvas.setAttribute('aria-label','Enlarge '+articles[style].querySelector('h2').innerText)
 canvas.setAttribute('role','button')
 canvas.tabIndex=0
 canvas.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();canvas.click()}}
 resize()
}
function draw(){
 studies.forEach(({ready,scene,renderer},i)=>{
  if(ready&&!articles[i].hidden)renderer.render(scene,camera)
 })
}
function resize(){
 studies.forEach(({renderer},i)=>{
  if(articles[i].hidden)return
  const width=Math.round(articles[i].clientWidth*Math.min(2,devicePixelRatio))
  renderer.setSize(width,Math.round(width*.7),false)
 })
 draw()
}
function focusStudy(i){
 focused=i
 document.body.classList.toggle('focus',i>=0)
 compare.hidden=i===-1
 pair.hidden=i===-2
 articles.forEach((a,j)=>a.hidden=i===-2?(j!==1&&j!==3):i>=0&&j!==i)
 resize()
}
const pair=document.querySelector('#pair')
pair.onclick=()=>focusStudy(-2)
compare.onclick=()=>focusStudy(-1)
function updatePlay(){play.textContent=paused?'Play motion':'Pause motion'}
play.onclick=()=>{paused=!paused;updatePlay()}
updatePlay()
window.onresize=resize
window.onkeydown=e=>{
 if(e.metaKey||e.ctrlKey||e.altKey)return
 const i=['a','b','c','d'].indexOf(e.key.toLowerCase())
 if(i>=0||e.key==='Escape')focusStudy(i)
}
let last=0
function frame(now){
 requestAnimationFrame(frame)
 if(now-last<1000/30)return
 if(!paused){clock.value+=Math.min(80,now-last)/1000;draw()}
 last=now
}
requestAnimationFrame(frame)
function fromHash(){
 const id=location.hash.slice(1)
 focusStudy(id==='bd'?-2:['a','b','c','d'].indexOf(id))
}
window.addEventListener('hashchange',fromHash)
fromHash()
