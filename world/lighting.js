// Project the Cycles pass onto the corresponding meshes from the overview camera.
// Contact shadows sit under the assemblies.
function lightRegion(region,frame,url){
 loadLighting(region,()=>region==='nvidia'?[url,nvidiaClean]:[url],(texture,clean)=>{
  texture.colorSpace=T.SRGBColorSpace
  texture.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4)
  // Positions are measured from the exported brass housings in Blender units.
  function fixtures(prefix){
    if(region!=='hill')return []
    return root.getObjectByName(region).children.filter(o=>o.name.startsWith(prefix)).map(o=>{
      o.geometry.computeBoundingBox()
      const box=o.geometry.boundingBox
      const center=box.getCenter(new V())
      center.y=box.max.y
      return center
    })
  }
  const spots=fixtures('39 · Garden uplight')
  const material=new T.ShaderMaterial({
   defines:spots.length>=2?{GARDEN_SPOTS:1}:{},
   uniforms:{spots:{value:spots.slice(0,2)},night:nightMode,gardenTime,restaurantLight,palette:portfolioPalette,lightMap:{value:texture},frame:{value:new T.Vector4(...frame)}},
   vertexShader:`
    ${plantingShader}
    ${lampVertex}
    uniform vec4 frame;
    varying vec2 art;
    varying vec3 localPoint;
    void main(){
     lit=bulb;
     vec4 p=vec4(position,1.);
     #ifdef USE_INSTANCING
       p=instanceMatrix*p;
     #endif
     localPoint=p.xyz;
     vec4 world=modelMatrix*p;
     // Local exported vertices stay fixed when a joint or the coach moves.
     vec2 point=vec2(p.x, p.z*${Math.sin(pitch)}-p.y*${Math.cos(pitch)});
     art=.5+point*vec2(1.,-1.)/frame.zw;
     #ifdef PLANTING
      world=modelMatrix*vec4(gardenPose(p.xyz),1.);
     #endif
     gl_Position=projectionMatrix*viewMatrix*world;
    }`,
   fragmentShader:`

    ${portfolioGrade}
    ${nightShader}
    #ifdef GARDEN_SPOTS
    uniform vec3 spots[2];
    // A soft cone starting at the lawn and widening up the sign or trunk.
    float uplight(vec3 p,vec3 foot,vec3 target,float width){
      vec3 beam=target-foot;
      float t=dot(p-foot,beam)/dot(beam,beam);
      float d=length(p-foot-t*beam)/(4.+width*max(t,0.));
      return exp(-d*d)*smoothstep(-.2,.12,t)*(1.-smoothstep(.85,1.65,t));
    }
    #endif
    uniform sampler2D lightMap;
    uniform float gardenTime;
    uniform vec2 restaurantLight;
    uniform vec4 frame;
    varying vec2 art;
    #ifndef TREE_LIGHT
    varying vec3 localPoint;
    #endif
    void main(){
     vec3 color=texture2D(lightMap,art).rgb;
     color=swatch(color);
     #ifdef SHOP
       float x=frame.x+(art.x-.5)*frame.z;
       float pane=smoothstep(.09,.42,color.r-color.b)*smoothstep(.025,.18,color.g);
       float glow=1.-smoothstep(9.,34.,abs(x-restaurantLight.x));
       color+=vec3(.41,.19,.038)*glow*pane*restaurantLight.y;
     #endif
     #ifdef BRIDGE_PAINT
       // Recover the yellow enamel while retaining pale glints and dark rivets.
       float paint=smoothstep(.045,.23,color.g-color.b);
       color=mix(color,vec3(min(1.,color.r*1.16),color.g*1.06,color.b*.48),paint*.5);
     #endif
     vec3 result=evening(color);
     if(night){
       #ifdef GARDEN_SPOTS
        // Each cone is anchored to its fixture in the Blender hill frame.
        float beam=uplight(localPoint,spots[0],vec3(-99.,33.,484.),24.)
                  +uplight(localPoint,spots[1],vec3(-31.,30.,-25.),30.);
        result+=color*beam*vec3(.74,.61,.42);
       #endif
       #ifdef COACH
         // Light in coach space stays on the car around every bend.
         float h=localPoint.y;
         float cabin=exp(-pow(abs(h-32.)/9.,2.));
         float rim=smoothstep(42.,46.,h);
         float head=length(vec2(localPoint.x-64.65,h-17.5));
         float bounce=exp(-head*head/94.)*smoothstep(-43.,-34.,localPoint.z);
         result+=color*(1.-lit)*vec3(1.,.64,.31)*(.20+.29*cabin-.012*rim+.51*bounce);
         if(lit>.98)result=vec3(1.,.94,.68);
       #endif
       #ifdef DIE
         // The printed ink stays flush with the satin top.
         result=mix(color*.16,vec3(.47,.96,.041),lit);
       #endif
       #ifdef LEADS
         float glint=exp(-pow(abs(localPoint.y-5.)/2.8,2.));
         result=color*vec3(.48,.37,.22)+glint*vec3(.13,.067,.019);
       #endif
       #ifdef PACKAGE
         // Undo the Blender package taper to locate its rolled perimeter.
         float y=169.24-localPoint.z;
         float x=(localPoint.x+35.-.052*y)/(1.-.00048*y);
         float edge=min(63.-abs(x),103.5-abs(y));
         float bevel=exp(-abs(edge-1.3)*.63)*smoothstep(14.,19.,localPoint.y);
         result=color*vec3(.36,.45,.58)+bevel*vec3(.055,.076,.10);
         // Some fine strokes are visible only in the projected print pass.
         float printMask=smoothstep(.08,.24,color.g-color.b)*step(19.8,localPoint.y);
         result=mix(result,vec3(.47,.96,.041),printMask);
       #endif
       #ifdef ROBOT
         // Warm edge light from the leads, green bounce from the printed eye.
         float light=1.-smoothstep(20.,61.,localPoint.y);
         result+=color*(vec3(.37,.35,.31)+light*vec3(.047,.115,.012));
       #endif
       #ifdef LIGHTBOX
         // Warm porcelain behind the raised letters and between the four tiles.
         // Preserve a little of the baked occlusion around the edges.
         float edge=clamp(dot(color,vec3(.25,.65,.1)),0.,1.);
         result=vec3(.96,.895,.745)*(.74+.26*edge);
       #endif
       #ifdef LETTERS
         result=color*vec3(.44,.76,.97)+vec3(.001,.017,.084);
       #endif
       #ifdef TILE
         result=color*.88+vec3(.01,.008,.005);
       #endif
       #ifdef EMBLEM
         result=vec3(1.,.985,.94);
       #endif
       #ifdef TOWER
         // Small recessed wall wash inside the arcade, fading up the drum.
         float wash=1.-smoothstep(78.,104.,localPoint.y);
         result+=vec3(.22,.104,.029)*lit*wash;
       #endif
       #ifdef SPIRE
         float h=localPoint.y;
         float crown=smoothstep(115.,154.,h);
         float row=fract((h-3.5)/5.325);
         float windows=step(row,.24)*step(0.,h)*step(h,116.)*
           step(.29,fract(sin(floor(h/5.325)*7.3+floor(localPoint.x/3.))*153.8));
         result+=vec3(1.,.78,.48)*(.68*crown+.32*windows);
       #endif
       #ifdef PIER
         // Narrow pools beneath the deck, with a dark waterline.
         float down=smoothstep(-17.,6.,localPoint.y);
         result+=color*vec3(.34,.207,.105)*down*down;
       #endif
       #ifdef BRIDGE_PAINT
         // Model-space distances along the span, independent of zoom.
         vec2 west=vec2(-119.,54./${depth});
         vec2 span=vec2(238.,-55./${depth});
         float u=dot(localPoint.xz-west,span)/dot(span,span);
         float height=localPoint.y-11.*sin(u*3.141593);
         float nearTower=min(abs(u-.235),abs(u-.65))*length(span);
         float wash=exp(-nearTower*nearTower/165.)*exp(-max(0.,height)/33.);
         float crown=smoothstep(52.,76.,height);
         float deck=1.-smoothstep(0.,9.,abs(height-2.));
         vec3 brass=color*vec3(.092,.071,.055);
         vec3 light=vec3(1.,.61,.23)*(.27*wash+.092*crown+.054*deck);
         result=mix(brass+light*(.22+.78*color.r),vec3(1.,.82,.48),lit);
       #endif
       #ifdef RIVER
         // A still, diffuse pool of light below each pier.
         vec2 p=localPoint.xz;
         vec2 a=(p-vec2(-63.,177.))/vec2(23.,56.);
         vec2 b=(p-vec2(36.,87.))/vec2(25.,56.);
         result=color*vec3(.047,.085,.154)+vec3(.108,.055,.012)*
                (exp(-dot(a,a))+exp(-dot(b,b)));
       #endif
     }
     // Signal opaque raised faces to the glow pass. The light behind
     // the lettering and tiles should only spill onto their surroundings.
     float cover=0.;
     #if defined(LETTERS) || defined(TILE)
       if(night)cover=.5;
     #endif
     gl_FragColor=vec4(result,${renderer.capabilities.isWebGL2?'cover':'1.'});
     #include <colorspace_fragment>
    }`
  })
  function accent(effect){
   return new T.ShaderMaterial({uniforms:material.uniforms,defines:{[effect]:1},
     vertexShader:material.vertexShader,fragmentShader:material.fragmentShader})
  }
  const coach=region==='car'&&accent('COACH')
  const robot=region==='nvidia'&&accent('ROBOT')
  const panel=region==='hill'&&accent('LIGHTBOX')
  const tile=region==='hill'&&accent('TILE')
  const letters=region==='hill'&&accent('LETTERS')
  const river=region==='bridge'&&accent('RIVER')
  const emblem=region==='hill'&&accent('EMBLEM')
  const pier=region==='bridge'&&accent('PIER')
  const tower=region==='pittsburgh'&&accent('TOWER')
  const pyramid=region==='sf'&&accent('SPIRE')
  const shop=region==='pittsburgh'&&accent('SHOP')
  let steel
  if(region==='bridge'){
   steel=new T.ShaderMaterial({
    uniforms:material.uniforms,defines:{BRIDGE_PAINT:1},
    vertexShader:material.vertexShader,fragmentShader:material.fragmentShader
   })
  }
  let ink
  if(region==='car'){
   ink=railInk
  }
  const garden=gardenMaterials(material)
  const base=[]
  scene.traverse(o=>{
   if(o.isMesh && !o.name.startsWith('35 · Orchard fruit') && o.userData.region===region && (!o.material.transparent || o.material.userData.window!==undefined)){
    // Identify marker components by Blender paint, independent of mesh order.
    if(panel&&o.name.includes('garden marker')){
      const paint=new T.Color().fromBufferAttribute(o.geometry.attributes.color,0).getHex()
      if(paint===0xfffbeb||paint===0xfffdf5)o.material=panel
      else if([0xf25022,0x7fba00,0x00a4ef,0xffb900].includes(paint))o.material=tile
      else o.material=material
    }
    else if(letters&&o.name==='intel')o.material=letters
    else if(river&&o.name==='08 · River')o.material=river
    else if(emblem&&o.name==='35 · Apple emblem'){
     const tree=garden(o)
     emblem.defines.PLANTING=1
     emblem.uniforms=tree.uniforms
     o.material=emblem
    }
    else if(pier&&o.name.startsWith('03 · Ashlar'))o.material=pier
    else if(tower&&o.name.startsWith('15 · Boiler house shoulders'))o.material=tower
    else if(pyramid&&o.name.includes('Transamerica Pyramid'))o.material=pyramid
    else if(shop && o.name.startsWith('20 · '))o.material=shop
    else if(ink && o.name.startsWith('50 · Ink rail'))o.material=ink
    else if(coach)o.material=coach
    else if(robot)o.material=robot
    else if(steel && /^(01 · Octagonal|04 ·|05 ·|06 ·)/.test(o.name))o.material=steel
    else o.material=garden(o)
    if(region==='nvidia'&&!/^(Pip|Newton)/.test(o.name))base.push(o)
   }
  })
  if(base.length){
   clean.colorSpace=T.SRGBColorSpace
   const finish={}
   for(const o of base){
    const effect=o.name.startsWith('64 ·')?'DIE':o.name.startsWith('62 ·')?'LEADS':'PACKAGE'
    if(!finish[effect]){
     const surface=accent(effect)
     surface.uniforms={...material.uniforms,lightMap:{value:clean}}
     finish[effect]=surface
    }
    o.material=finish[effect]
   }
  }
 })
}
