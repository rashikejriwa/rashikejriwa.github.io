// Orthographic depth is linear, so the same cavity radius works at all zooms.
const drawStill = (() => {
  if (!renderer.capabilities.isWebGL2) return () => renderer.render(scene, camera)
  const target = new T.WebGLRenderTarget(1,1)
  target.samples = Math.min(4,renderer.capabilities.maxSamples)
  target.depthTexture = new T.DepthTexture(1,1)
  const pass = new T.Scene()
  const screen = new T.OrthographicCamera(-1,1,1,-1,0,1)
  const extent = new T.Vector2()
  // Blur the bright panes separately at a lower resolution. The detailed
  // world, including the still water, is always sampled at native resolution.
  const glow=new T.WebGLRenderTarget(1,1,{depthBuffer:false})
  const material = new T.ShaderMaterial({
    uniforms: {
      night:nightMode, glowMap:{value:glow.texture}, colorMap:{value:target.texture}, depthMap:{value:target.depthTexture},
      extent:{value:extent}, range:{value:camera.far-camera.near}
    },
    vertexShader:`
      varying vec2 coord;
      void main(){coord=uv; gl_Position=vec4(position.xy,0.,1.);}
    `,
    fragmentShader:`
      varying vec2 coord;
      uniform sampler2D colorMap,depthMap,glowMap;
      uniform vec2 extent;
      uniform float range;
      uniform bool night;
      float depthAt(vec2 uv){return texture2D(depthMap,uv).r*range;}
      void main(){
        vec4 pixel=texture2D(colorMap,coord);
        vec3 base=pixel.rgb;
        float z=depthAt(coord);
        float shade=0.;
        if(pixel.a>.99 && z<range-1.){
          vec2 dir=vec2(1.,0.);
          for(int i=0;i<16;i++){
            float radius=1.3+float(i)*.85;
            vec2 offset=dir*radius/extent;
            float a=z-depthAt(coord+offset);
            float b=z-depthAt(coord-offset);
            float cavity=max(0.,a+b-.35);
            shade+=min(1.,cavity/radius)*(1.-smoothstep(12.,52.,max(abs(a),abs(b))));
            dir=mat2(.08743,.99617,-.99617,.08743)*dir;
          }
          base*=exp(-shade*vec3(.052,.064,.074));
          base=mix(vec3(dot(base,vec3(.21,.72,.07))),base,1.08);
        }
        if(night){
          // The eight-bit linear render target rounds very dark blues.
          // Reconstruct the CSS sky in the final pass at full precision.
          if(z>=range-1.&&max(base.r,max(base.g,base.b))<.012)
            base=vec3(.00182,.00273,.00561);
          vec2 spill=vec2(0.);
          for(int j=-8;j<=8;j++){
            float t=float(j);
            spill+=texture2D(glowMap,coord+vec2(0.,t*1.65/extent.y)).rg*exp(-.055*t*t);
          }
          float raised=1.-smoothstep(.03,.2,abs(pixel.a-.5));
          base+=spill.r*vec3(.235,.094,.021)*mix(1.,.04,raised);
          base+=spill.g*vec3(.006,.014,.001);
        }
        gl_FragColor=vec4(max(base,vec3(0.)),1.);
        #include <colorspace_fragment>
      }
    `
  })
  const quad=new T.Mesh(new T.PlaneGeometry(2,2),material)
  pass.add(quad)
  const lights=new T.ShaderMaterial({
    uniforms:{colorMap:material.uniforms.colorMap,extent:material.uniforms.extent},
    vertexShader:material.vertexShader,
    fragmentShader:`
      varying vec2 coord;
      uniform vec2 extent;
      uniform sampler2D colorMap;
      void main(){
        vec2 spill=vec2(0.);
        for(int i=-8;i<=8;i++){
          float t=float(i);
          vec3 c=texture2D(colorMap,coord+vec2(t*1.65/extent.x,0.)).rgb;
          float green=smoothstep(.66,.9,c.g)*smoothstep(.18,.38,c.g-c.r);
          float warm=smoothstep(.33,.76,c.r)*smoothstep(.08,.29,c.g-c.b);
          spill+=vec2(warm*(1.-green),green)*exp(-.055*t*t);
        }
        gl_FragColor=vec4(spill/7.52,0.,1.);
      }`
  })
  renderer.setClearColor(0xffffff,1)
  return () => {
    extent.set(camera.right-camera.left,camera.top-camera.bottom)
    target.setSize(canvas.width,canvas.height)
    renderer.setRenderTarget(target)
    renderer.render(scene,camera)
    if(nightMode.value){
      glow.setSize(Math.ceil(Math.min(canvas.width/2,extent.x)),Math.ceil(Math.min(canvas.height/2,extent.y)))
      quad.material=lights
      renderer.setRenderTarget(glow)
      renderer.render(pass,screen)
      quad.material=material
    }
    renderer.setRenderTarget(null)
    renderer.render(pass,screen)
  }
})()
