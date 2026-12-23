// The study controls the same uniform used on the portfolio.
(() => {
  const buttons = [...document.querySelectorAll('#palettes button')]
  const requested = new URLSearchParams(location.search).get('palette')
  const choice = portfolioPalette
  function show(index){
    choice.value=index
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)))
    draw()
  }
  buttons.forEach((b,i)=>b.onclick=()=>show(i))
  window.addEventListener('keydown',e=>{
    if(!e.metaKey&&!e.ctrlKey&&!e.altKey&&/^[0-4]$/.test(e.key))show(Number(e.key))
  })
  show(buttons[requested] ? Number(requested) : choice.value)
})()
