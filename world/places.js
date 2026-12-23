// Ellicott City
let md=ground(180,819)
shadow(md,5,5,311,263,-7)
shadow(md,-65,50,164,177,-4)
shadow(md,54,28,195,185,-4)
const ellicottModel=mountEllicott(md)
shadow(md,-32,112,53,47,1.25)
shadow(md,75,46,94,65,1.26)
for(const [x,y,w,d] of [
 [557,694,275,150],[608,735,198,177],[755,738,245,158],
 [858,735,141,138],[903,716,94,146],
 [989,613,95,141],[1054,477,100,151],[1128,369,124,160]
])shadow(ground(x,y),0,0,w,d,-6)

shadow(ground(1360,268),0,0,344,162,-6)

let stop=ground(1375,537)
shadow(stop,1,0,58,104,-3)
for (const side of [-1,1]) shadow(stop,side*2,-side*22,40,36,-1)
shadow(ground(1265,850),0,6,194,291,-5)

// Use the exported Blender centerline so contact shadows follow every turn.
function walkShadow(points){
 const shade=paint(1024,1400,ctx=>{
  ctx.scale(2,2)
  ctx.translate(-814,-174)
  ctx.lineCap=ctx.lineJoin='round'
  ctx.beginPath()
  for(const [x,y] of points)ctx.lineTo(x,y)
  ctx.strokeStyle='#994b1a2b'
  ctx.lineWidth=31
  ctx.filter='blur(13px)'
  ctx.stroke()
  ctx.filter='blur(6px)'
  ctx.lineWidth=25
  ctx.strokeStyle='#9a502434'
  ctx.stroke()
 })
 const pad=mesh(ground(1070,524),shade,plane,0,-6,0,512,700/depth,1)
 pad.name="Walk shadow"
 pad.rotation.x=-Math.PI/2
}
