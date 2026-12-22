const el = id => document.getElementById(id)
const tau = Math.PI * 2
const clamp = x => Math.max(0, Math.min(1,x))
const badge = document.createElement('canvas')
badge.width = badge.height = 480
let portrait
function circle(ctx,x,y,r,color) {
  ctx.beginPath()
  ctx.arc(x,y,r,0,tau)
  ctx.fillStyle = color
  ctx.fill()
}
function paintBadge() {
  const ctx = badge.getContext('2d')
  const style = el('rim').value
  const ice = style === 'ice'
  const metal = ctx.createLinearGradient(0,0,170,450)
  const shades = ice ? ['#f6ffff','#76baff','#eaffff','#426ca7'] : ['#fff5bf','#af6324','#fff1ab','#87401a']
  shades.forEach((color,i)=>metal.addColorStop(i/3,color))
  ctx.clearRect(0,0,480,480)
  circle(ctx,240,240,232,metal)
  circle(ctx,240,240,223,style==='pine'?'#0b382b':ice?'#234b71':'#632223')
  ctx.save()
  ctx.translate(240,240)
  for(let i=0;i<48;i++){
    ctx.rotate(tau/48)
    if(style==='pine'){
      for(let side of [-1,1]){
        ctx.beginPath()
        ctx.ellipse(0,-210,21,6,side*.58,0,tau)
        ctx.fillStyle=i%2?'#409268':'#1b684c'
        ctx.fill()
      }
    }
    if(style==='ice'||style==='star'){
      ctx.fillStyle=metal
      ctx.beginPath()
      const length = i%3 ? 9 : 23
      ctx.moveTo(0,-210-length)
      ctx.lineTo(7,-210)
      ctx.lineTo(0,-210+length)
      ctx.lineTo(-7,-210)
      ctx.fill()
    }else if(style==='gold'||i%3===0){
      circle(ctx,0,-210,style==='gold'?5:10,i%2&&style==='pine'?'#e22f34':'#ffd787')
      circle(ctx,-2,-213,2.5,'#fff8d9')
    }
  }
  ctx.restore()
  circle(ctx,240,240,194,metal)
  ctx.save()
  ctx.beginPath()
  const radius=style==='plain'?232:185
  ctx.arc(240,240,radius,0,tau)
  ctx.clip()
  ctx.fillStyle='#29172a'
  ctx.fillRect(0,0,480,480)
  const size=Math.min(portrait.width,portrait.height)/Number(el('scalePhoto').value)
  const offset=(dimension,id)=>(dimension-size)*Number(el(id).value)/100
  ctx.drawImage(portrait,offset(portrait.width,'cropX'),offset(portrait.height,'cropY'),size,size,240-radius,240-radius,2*radius,2*radius)
  const glass=ctx.createLinearGradient(0,55,0,425)
  glass.addColorStop(0,'#fff0c556')
  glass.addColorStop(.5,'#fff0c500')
  glass.addColorStop(1,'#53130645')
  ctx.fillStyle=glass
  ctx.fillRect(0,0,480,480)
  ctx.restore()
  texture=ctx.getImageData(0,0,480,480).data
  cachedPlane=null
  const thumb=el('photoSample').getContext('2d')
  thumb.clearRect(0,0,160,160)
  thumb.drawImage(badge,0,0,160,160)
}
// Each matrix comes directly from the camera and swinging frame in pendant.py.
const planes = ['portraitPlane','widePlane'].map(id=>{
  const node=el(id)
  const data=JSON.parse(atob(node.textContent))
  node.remove()
  return data
})
const covers=['portraitCover','wideCover'].map(id=>{
  const node=el(id)
  const {image,plane}=JSON.parse(atob(node.textContent))
  node.remove()
  const layer=new Image()
  layer.src='data:image/png;base64,'+image
  return {layer,plane}
})

export function drawCover(ctx){
  if(!hasPhoto())return
  const {width,height}=ctx.canvas
  const wide=width>height
  const {layer,plane}=covers[+wide]
  if(!layer.naturalWidth)return
  ctx.drawImage(layer,0,0,width,height)
  projectPhoto(ctx,wide,plane)
}

const patch=document.createElement('canvas')
const surface=patch.getContext('2d')
let texture, cachedPlane

export function hasPhoto(){
  return Boolean(portrait && el('usePhoto').checked)
}

function projectPhoto(ctx,wide,plane,opacity=1){
  if(!plane||!hasPhoto())return
  const width=wide?1280:720, height=wide?720:1280
  const [a,b,c,d,e,f,g,h]=plane
  const corners=[[0,0],[1,0],[1,1],[0,1]].map(([u,v])=>{
    const depth=g*u+h*v+1
    return [width*(a*u+b*v+c)/depth,height*(d*u+e*v+f)/depth]
  })
  const left=Math.max(0,Math.floor(Math.min(...corners.map(p=>p[0]))))
  const top=Math.max(0,Math.floor(Math.min(...corners.map(p=>p[1]))))
  const right=Math.min(width,Math.ceil(Math.max(...corners.map(p=>p[0]))))
  const bottom=Math.min(height,Math.ceil(Math.max(...corners.map(p=>p[1]))))
  if(right<=left||bottom<=top)return
  if(cachedPlane!==plane){
    patch.width=right-left
    patch.height=bottom-top
    const pixels=surface.createImageData(patch.width,patch.height)
    const output=pixels.data
    // Inverse projection avoids cracks when the pendant rotates out of plane.
    for(let row=0;row<patch.height;row++){
      const y=(top+row+.5)/height
      for(let col=0;col<patch.width;col++){
        const x=(left+col+.5)/width
        const depth=(d*h-e*g)*x+(b*g-a*h)*y+a*e-b*d
        const u=((e-f*h)*x+(c*h-b)*y+b*f-c*e)/depth
        const v=((f*g-d)*x+(a-c*g)*y+c*d-a*f)/depth
        if((u-.5)**2+(v-.5)**2>.25)continue
        const sx=8+u*463, sy=8+v*463
        const ix=Math.floor(sx), iy=Math.floor(sy)
        const dx=sx-ix, dy=sy-iy
        const target=4*(row*patch.width+col)
        const source=4*(iy*480+ix)
        for(let channel=0;channel<4;channel++){
          const i=source+channel
          const upper=texture[i]*(1-dx)+texture[i+4]*dx
          const lower=texture[i+1920]*(1-dx)+texture[i+1924]*dx
          output[target+channel]=upper*(1-dy)+lower*dy
        }
      }
    }
    surface.putImageData(pixels,0,0)
    cachedPlane=plane
  }
  const scale=ctx.canvas.width/width
  ctx.save()
  ctx.globalAlpha=opacity
  ctx.drawImage(patch,left*scale,top*scale,patch.width*scale,patch.height*scale)
  ctx.restore()
}

const names='牡丹 菊花 千轮菊 八重芯 锦冠 黄金垂柳 银色瀑布 流星雨 星尘 萤火 克罗塞特 蜂飞 眨眼星 变色龙 螺旋星轨 土星环 双重光环 六芒雪花 星芒 蒲公英'.split(' ')
const presets=[
  ['原版',[],[]],
  ['经典圣诞',[0,2,5,12,17],['#ff5551','#71ffb3','#ffcc73']],
  ['极光之夜',[7,8,11,13,14,15],['#61ffda','#9990ff','#5dcaff']],
  ['黄金盛典',[1,2,3,4,5,10],['#ffaf42','#ffedab','#ffcf74']],
  ['冰雪之境',[6,8,12,16,17,18],['#a6dfff','#e4faff','#929bff']],
  ['浪漫星河',[0,7,9,13,15,19],['#ffa5cc','#ffdd99','#c9a0ff']]
]
function randomStream(seed){
  return ()=>{
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    return seed/4294967296
  }
}
let seed=12345, show=[], sample, timer
const sprites=new Map()
function glow(ctx,x,y,r,color){
  if(!sprites.has(color)){
    const img=document.createElement('canvas')
    img.width=img.height=64
    const brush=img.getContext('2d')
    const gradient=brush.createRadialGradient(32,32,0,32,32,32)
    gradient.addColorStop(0,'white')
    gradient.addColorStop(.16,color)
    gradient.addColorStop(.4,color+'66')
    gradient.addColorStop(1,color+'00')
    circle(brush,32,32,32,gradient)
    sprites.set(color,img)
  }
  ctx.drawImage(sprites.get(color),x-r,y-r,2*r,2*r)
}
function burst(type,random,colors){
  const primary=colors[Math.floor(random()*colors.length)]
  const second=colors[(colors.indexOf(primary)+1)%colors.length]
  const count=[126,80,160,180,120,86,85,30,170,65,112,60,150,108,96,126,122,114,96,106][type]
  const particles=[]
  for(let i=0;i<count;i++){
    const phase=random()*tau
    let angle=i*tau/count
    let speed=Math.sqrt(1-random()**2)
    let color=primary, gravity=.29, drag=2.1, length=.045
    let split=0, twist=0, wind=0
    switch(type){
      case 0: speed*=.95; break
      case 1: speed=.9+random()*.1; length=.36; break
      case 2: angle=Math.floor(i/16)*tau/10; speed=.66; split=.38; color=i%3?primary:second; break
      case 3: speed=.25+.24*(i%4); color=i%2?primary:second; break
      case 4: speed=.75+random()*.3; gravity=.76; length=.32; color='#ffd37e'; break
      case 5: angle=Math.PI*(1+random()); gravity=1.38; length=.52; color='#ffc45e'; break
      case 6: angle=Math.PI*(1.17+random()*.66); gravity=1.65; length=.46; color='#d7edff'; break
      case 7: angle=2.28; speed=.68+random()*.7; wind=random()*1.65-.83; length=.34; drag=.7; break
      case 8: gravity=.08; speed*=.86; length=0; break
      case 9: gravity=-.24; speed*=.73; color='#ffe77d'; length=0; break
      case 10: angle=Math.floor(i/4)*tau/28; speed=.68; split=.36; length=.11; break
      case 11: twist=random()>.5?1.6:-1.6; length=.16; break
      case 12: length=0; break
      case 13: length=.135; break
      case 14: angle=i%3*tau/3; speed=.16+.85*i/count; twist=speed*5; length=.13; break
      case 15: if(i%2) speed*=.54; else color=second; break
      case 16: color=i%2?primary:second; break
      case 17: angle=Math.floor(i/19)*tau/6-Math.PI/2; speed=(i%19+1)/19; color='#c0ecff'; break
      case 18: angle=i%8*tau/8; speed=.18+.9*random(); length=.28; break
      case 19: speed=.93+.07*random(); length=.64; gravity=.11; break
    }
    particles.push({angle,speed,color,gravity,drag,length,split,twist,wind,phase,i,life:.77+.23*random()})
  }
  return {particles,type,primary,second}
}
function position(p,t,type){
  const reach=p.speed*(1-Math.exp(-p.drag*t))*1.14
  const angle=p.angle+p.twist*t
  let x=Math.cos(angle)*reach, y=Math.sin(angle)*reach
  if(p.split){
    const offset=p.split*clamp((t-.32)*2.5)
    const direction=type===10?p.i%4*Math.PI/2:p.i*tau/16
    x+=Math.cos(direction)*offset
    y+=Math.sin(direction)*offset
  }
  if(type===15&&p.i%2===0||type===16){
    y=y*.28+x*(p.i%2?.44:-.44)
  }
  if(type===17&&p.i%19>=11){
    const branch=(p.i%4+1)*.076*reach
    const side=p.i%8<4?1:-1
    x=.59*reach*Math.cos(angle)+branch*Math.cos(angle+side*.94)
    y=.59*reach*Math.sin(angle)+branch*Math.sin(angle+side*.94)
  }
  if(type===7){ x+=p.wind+.38; y+=.27*Math.sin(p.phase)-.44 }
  if(type===9||type===11)x+=.07*Math.sin(p.phase+12*t)*t
  return [x,y+p.gravity*t*t]
}
function drawBurst(ctx,event,t,x,y,r){
  const {particles,type,primary,second}=event
  ctx.save()
  ctx.translate(x,y)
  ctx.scale(r,r)
  ctx.globalCompositeOperation='lighter'
  if(t<0){
    ctx.globalAlpha=clamp(1+t*5)
    glow(ctx,0,-t*4,.055,primary)
    ctx.restore()
    return
  }
  if(t<.23){
    ctx.globalAlpha=(1-t/.23)*.7
    glow(ctx,0,0,.45,primary)
  }
  const trail=Number(el('trail').value)/100
  for(const p of particles){
    if(t>=p.life)continue
    const [px,py]=position(p,t,type)
    const color=type===13&&t>.37?second:p.color
    let alpha=clamp((p.life-t)*2.3)
    if([8,9,12].includes(type))alpha*=.55+.45*Math.sin(p.phase+t*(type===12?46:14))
    if(p.length){
      ctx.beginPath()
      ctx.moveTo(px,py)
      for(let j=1;j<=4;j++)ctx.lineTo(...position(p,Math.max(0,t-p.length*trail*j/4),type))
      ctx.strokeStyle=color
      ctx.globalAlpha=alpha*(type===19?.23:.58)
      ctx.lineWidth=.008
      ctx.stroke()
    }
    ctx.globalAlpha=alpha
    glow(ctx,px,py,type===9?.07:.041,color)
  }
  ctx.restore()
}
function compose(){
  const types=Array.from(el('shells').querySelectorAll('[aria-pressed=true]'),b=>Number(b.value))
  const colors=Array.from(el('colors').querySelectorAll('input'),c=>c.value)
  const random=randomStream(seed)
  const step=1.25/6
  const interval=6-Number(el('density').value)
  show=[]
  if(!types.length)return
  const queue=[]
  function add(beat,side){
    if(!queue.length)queue.push(...types)
    const index=Math.floor(random()*queue.length)
    const type=queue.splice(index,1)[0]
    const start=beat*step+(el('sync').checked?0:random()*.26-.13)
    show.push({...burst(type,random,colors),start,side,height:random(),size:.77+.28*random()})
  }
  const count=Math.max(types.length,Math.ceil(25/interval))
  for(let i=0;i<count;i++){
    const beat=75+Math.floor(25*i/count)
    // Leave room for the original heart on the left.
    add(beat,beat>=89&&beat<=93?1:i%2)
  }
  if(el('finale').checked){add(100,0);add(100,1)}
}
export function decorate(ctx,seconds){
  const {width:w,height:h}=ctx.canvas
  const wide=w>h
  const frame=Math.min(674,Math.floor(seconds*30+.0001))
  const opacity=frame>=75&&frame<80?(frame-75)/5:1
  projectPhoto(ctx,wide,planes[+wide][frame],opacity)
  if(seconds<15||!show.length)return
  for(const event of show){
    const t=(seconds-event.start)/1.55
    if(t<-.2||t>=1)continue
    const x=w*(wide ? (event.side ? .885 : .544) : (event.side ? .83 : .17))
    const y=h*(wide ? .16+.19*event.height : .295+.078*event.height)
    const r=Math.min(w,h)*.139*event.size*Number(el('sizeFX').value)/100
    if(el('light').checked&&t>=0&&t<.3){
      ctx.save()
      const wash=ctx.createRadialGradient(x,y,0,x,y,r*4)
      wash.addColorStop(0,event.primary+'50')
      wash.addColorStop(1,event.primary+'00')
      ctx.globalAlpha=1-t/.3
      ctx.globalCompositeOperation='screen'
      ctx.fillStyle=wash
      ctx.fillRect(0,0,w,h)
      ctx.restore()
    }
    drawBurst(ctx,event,t,x,y,r)
  }
}

export function setupEffects(seekPhoto,refresh,previewTail,report){
  const panel=el('effects')
  const file=el('photoFile')
  let request=0
  function updatePhoto(){
    if(!portrait)return
    paintBadge()
    seekPhoto()
  }
  file.onchange=async()=>{
    const image=file.files[0]
    if(!image)return
    const token=++request
    file.value=''
    try{
      const bitmap=await createImageBitmap(image)
      if(token!==request||panel.disabled){bitmap.close();return}
      portrait?.close()
      portrait=bitmap
      el('photoTools').hidden=false
      el('usePhoto').checked=true
      el('cropX').value=el('cropY').value=50
      el('scalePhoto').value=1
      updatePhoto()
    }catch{report('无法读取头像，请选择 JPG、PNG 或 WebP 图片。','fail')}
  }
  el('removePhoto').onclick=()=>{
    request++
    portrait?.close()
    portrait=null
    texture=null
    cachedPlane=null
    el('photoTools').hidden=true
    badge.getContext('2d').clearRect(0,0,480,480)
    el('photoSample').getContext('2d').clearRect(0,0,160,160)
    seekPhoto()
  }
  el('photoTools').oninput=updatePhoto
  el('seeTrain').onclick=()=>seekPhoto(true)
  const menu=el('themes')
  presets.forEach(([title],i)=>menu.add(new Option(title,i)))
  menu.add(new Option('自由搭配','custom'))
  const sampleCanvas=el('shellSample')
  const brush=sampleCanvas.getContext('2d')
  let sampleStart=0
  function animate(now){
    timer=0
    if(!el('firePanel').open||!sample||panel.disabled)return
    brush.clearRect(0,0,360,240)
    drawBurst(brush,sample,((now-sampleStart+360)%1900)/1700,180,107,101*el('sizeFX').value/100)
    timer=requestAnimationFrame(animate)
  }
  function inspect(type){
    if(type!==sample?.type)sampleStart=performance.now()
    sample=burst(type,randomStream(86),Array.from(el('colors').children,c=>c.value))
    el('sampleTitle').textContent=names[type]
    if(!timer)timer=requestAnimationFrame(animate)
  }
  const buttons=names.map((name,i)=>{
    const b=document.createElement('button')
    b.type='button'
    b.value=i
    b.textContent=name
    b.onmouseenter=b.onfocus=()=>inspect(i)
    b.onclick=()=>{
      b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true')
      menu.value='custom'
      inspect(i)
      rebuild()
    }
    el('shells').append(b)
    return b
  })
  function rebuild(){
    compose()
    el('shuffle').disabled=!show.length
    el('showStatus').textContent=show.length?'已选 '+buttons.filter(b=>b.getAttribute('aria-pressed')==='true').length+' 种 · 叠加在原片烟花上':'原片烟花 · 点选下方花样添加'
    refresh()
  }
  function theme(){
    if(menu.value==='custom')return
    const [,types,colors]=presets[Number(menu.value)]
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',types.includes(i)))
    Array.from(el('colors').children).forEach((c,i)=>c.value=colors[i]||presets[1][2][i])
    inspect(types[0]??0)
    rebuild()
  }
  menu.onchange=theme
  el('firePanel').oninput=e=>{
    if(e.target===menu)return
    if(e.target.type==='color'){
      menu.value='custom'
      sprites.clear()
      inspect(sample.type)
    }
    rebuild()
  }
  el('shuffle').onclick=()=>{
    seed=(seed+16381)>>>0
    rebuild()
    previewTail()
  }
  el('seeShow').onclick=previewTail
  el('firePanel').ontoggle=()=>inspect(sample.type)
  new MutationObserver(()=>{if(!panel.disabled)inspect(sample.type)}).observe(panel,{attributes:true,attributeFilter:['disabled']})
  theme()
}
