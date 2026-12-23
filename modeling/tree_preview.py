"""Build standalone A/B previews with the portfolio camera and interactions.
Run blender -b --factory-startup -P modeling/build.py -- --tree=A hill
and repeat for B, then python3 modeling/tree_preview.py.
"""
from pathlib import Path
import hashlib,re
web=Path(__file__).resolve().parent.parent/'world'
for option in 'AB':
    if not (web/f'tree-{option}-parts.js').exists():continue
    def link(match):
        path=web/match[1].replace('hill-',f'tree-{option}-')
        return f'"{path.name}?v={hashlib.sha256(path.read_bytes()).hexdigest()[:10]}"'
    html=re.sub(r'"(hill-[a-z]+\.js)\?v=[a-f0-9]+"',link,(web/'index.html').read_text())
    controls="""<style>
    #trees{position:fixed;left:4.2%;bottom:4%;display:flex;gap:1.6em;align-items:center;background:#fffffff2;padding:.5em 0}
    #trees a{color:inherit;text-decoration:none}
    #trees a:hover,#trees a[aria-current]{text-decoration:underline;text-underline-offset:5px}
    </style>
    <div id="trees" role="group" aria-label="Apple tree studies">
    <a href="tree-A.html#apple">A · Layered</a>
    <a href="tree-B.html#apple">B · Spreading</a>
    <button data-id="apple">Close-up</button><button id="all">Overview</button>
    </div>
    <script>
    document.querySelector('#all').onclick=()=>select('')
    for(const link of document.querySelectorAll('#trees a')){
      if(link.pathname===location.pathname)link.setAttribute('aria-current','page')
      link.onclick=e=>{
        link.hash=active
        if(link.pathname===location.pathname){
          e.preventDefault()
          motion.orchard.setStyle()
          draw()
        }
      }
    }
    </script>"""
    (web/f'tree-{option}.html').write_text(html.replace('</body>',controls+'\n</body>'))
