import { decorate, setupEffects, hasPhoto, drawCover } from './effects.js';
import { Input, BufferSource, MP4, VideoSampleSink, EncodedPacketSink, EncodedAudioPacketSource, Output, Mp4OutputFormat, BufferTarget, CanvasSource, canEncodeVideo } from 'mediabunny';

import { GIFEncoder,applyPalette } from 'gifenc';
const $=id=>document.getElementById(id);
const [poster,movie,ink,card,play,seek,sound,editor,writing,to,from,note,idea,jpg,mp4,notice,viewer]=['poster','movie','ink','card','play','seek','sound','editor','writing','recipient','author','note','idea','jpg','mp4','notice','viewer'].map($);
const gif=$('gif'),enlarged=$('enlarged'), ectx=enlarged.getContext('2d',{alpha:false});
const duration=22.5, last=$('last');
const defaultMessage=notice.textContent;
let busy=false,previewing=false,loop=0,downloadURL,zoomURL;
const suggestions=[
 '把这一树的好运，都送给你',
 '愿你的每个小心愿，都在悄悄实现',
 '今年也辛苦啦，圣诞快乐！',
 '要一起看好多好多次初雪',
 '这一站是圣诞，下一站是心想事成',
 '路再远，也给你留了靠窗的座位',
 '圣诞快乐！下次见面，请你喝热可可',
 '就算隔得再远，也想和你看同一场烟花',
 '这场烟花，只为你放一次',
 '很高兴又和你做了一年朋友',
 '愿你平安，愿我们常常见面'
];
function bytes(id){
 const el=$(id);
 const raw=el.textContent.trim();
 const out=typeof Uint8Array.fromBase64==='function'?Uint8Array.fromBase64(raw):Uint8Array.from(atob(raw),c=>c.charCodeAt(0));
 el.remove();
 return out;
}
const showTo=$('showTo'),showBy=$('showBy');
const formats=[$('vertical'),$('horizontal')];
const assets=[['gifdata','mp4data','jpgdata'],['widegif','widemp4','widejpg']].map(([gifId,filmId,imgId])=>{
 const data=bytes(filmId);
 return {data,gif:bytes(gifId),url:URL.createObjectURL(new Blob([data],{type:'video/mp4'})),image:URL.createObjectURL(new Blob([bytes(imgId)],{type:'image/jpeg'}))};
});
const carriageFilms=['portraitFilm','wideFilm'].map(id=>{
 const data=bytes(id);
 return {data,url:URL.createObjectURL(new Blob([data],{type:'video/mp4'}))};
});
let wide=false,version=0;
function currentFilm(){
 return (hasPhoto()?carriageFilms:assets)[Number(wide)];
}
function switchFormat(next,init=false){
 if(busy||(!init&&next===wide))return;
 const resume=previewing&&!movie.paused;
 const at=previewing?movie.currentTime:0;
 const token=++version;
 movie.pause();
 wide=next;
 document.body.classList.toggle('wide',wide);
 formats.forEach((b,i)=>b.setAttribute('aria-pressed',String(Boolean(i)===wide)));
 const asset=assets[Number(wide)];
 poster.src=asset.image;
 movie.src=currentFilm().url;
 ink.width=wide?2560:1440;ink.height=wide?1440:2560;
 enlarged.width=wide?1280:720;enlarged.height=wide?720:1280;
 if(previewing)movie.currentTime=Math.min(at,duration-.034);
 if(!init){
  setState(defaultMessage);timeBar();playerLabel(resume);
  if(resume)movie.play().catch(()=>{if(token===version)playerLabel(false)});
 }
}
formats.forEach((btn,i)=>btn.onclick=()=>switchFormat(Boolean(i)));
switchFormat(false,true);
const smooth=x=>{const k=Math.max(0,Math.min(1,x));return k*k*(3-2*k)};
const clean=s=>s.replace(/[\r\n\s]+/g," ").trim();
const values=()=>({who:showTo.checked?clean(to.value):'',sender:showBy.checked?clean(from.value):'',wish:clean(note.value)});
const label=()=>('圣诞星光列车·'+(wide?'横屏':'竖屏')+(values().who?'·送给'+values().who:'')).replace(/[\\/:*?"<>|]/g,'');
const serif='"Noto Serif SC","Source Han Serif SC","Songti SC","STSong","SimSun",serif';
function diamond(ctx,x,y,r){
 ctx.beginPath();
 ctx.moveTo(x,y-r);
 for(let i=0;i<4;i++){
  const a=i*Math.PI/2;
  ctx.quadraticCurveTo(x+Math.cos(a-Math.PI/4)*r*.24,y+Math.sin(a-Math.PI/4)*r*.24,x+Math.cos(a)*r,y+Math.sin(a)*r);
 }
 ctx.closePath();
 ctx.fill();
}
function lettering(ctx,data,t=duration){
 t-=6.25;
 if(t<9.9)return;
 const w=ctx.canvas.width;
 ctx.save();
 const design=wide?1920:1080;
 ctx.scale(w/design,w/design);
 if(wide)ctx.translate(-25,0);
 ctx.textAlign='center';
 ctx.textBaseline='middle';
 ctx.shadowColor='rgba(1,9,25,.96)';
 ctx.shadowBlur=w*.0065;
 const {who,sender,wish}=data;
 const envelope=[who?'致 '+who:'', sender?sender+' 赠':''].filter(Boolean).join('   ✦   ');
 const double=Boolean(envelope&&wish);
 const line=(s,y,size,main,opacity)=>{
  ctx.save();
  ctx.globalAlpha=opacity;
  const heading=main?'600':'500';
  const max=wide?850:(main?893:894);
  const track=main?3.55:2.65;
  function setSize(px){
   ctx.font=heading+' '+px+'px '+serif;
   if('letterSpacing'in ctx)ctx.letterSpacing=track*px/size+'px';
  }
  setSize(size);
  let measure=ctx.measureText(s).width;
  if(measure>max){size=Math.max(24,size*max/measure);setSize(size);measure=ctx.measureText(s).width}
  const l=Math.min(((wide?925:1024)-measure)*.5-39,119);
  if(main&&l>18){
    ctx.save();
    ctx.shadowColor='#f6aa4eab';ctx.shadowBlur=w*.0055;
    for(let sign of [-1,1]){
      const x=540+sign*(measure*.5+36);
      const span=sign*(l-14),g=ctx.createLinearGradient(x,y,x+span,y);
      g.addColorStop(0,'#d9ac65');g.addColorStop(1,'#e1b06314');
      ctx.fillStyle=g;
      ctx.fillRect(x+sign*13,y-.85,span,1.7);
      ctx.fillStyle='#ffd986';diamond(ctx,x,y,9.25);
    }
    ctx.restore();
  }
  ctx.fillStyle=main?'#ffedce':'#ffe0a2';
  ctx.fillText(s,540,y+(1-opacity)*8,max);
  ctx.restore();
 };
 if(wide){
  if(wish)line(wish,double?735:753,46,true,smooth((t-10.78)/.84));
  if(envelope)line(envelope,double?819:753,double?36:46,!double,smooth((t-11.02)/.87));
  ctx.restore();return;
 }
 if(envelope)line(envelope,double?256:282,double?27.5:42,!double,smooth((t-10.05)/.81));
 if(wish)line(wish,double?311:282,double?40:42,true,smooth((t-(double?10.34:10.12))/.88));
 ctx.restore();
}
const ictx=ink.getContext('2d');
function updateTitle(time=movie.currentTime){
 ictx.clearRect(0,0,ink.width,ink.height);
 if(previewing)decorate(ictx,time);
 else drawCover(ictx);
 lettering(ictx,values(),previewing?movie.currentTime:duration);
}
function setState(s,css=''){
 notice.className=css;
 notice.textContent=s;
}
function updateBigger(time=movie.currentTime){
 if(viewer.open&&viewer.classList.contains("movieview")){
  if(movie.readyState>1)ectx.drawImage(movie,0,0,enlarged.width,enlarged.height);
  decorate(ectx,time);
  lettering(ectx,values(),movie.currentTime);
 }
}
function timeBar(time=movie.currentTime){
 updateBigger(time);
 const val=previewing?movie.currentTime:0;
 seek.value=val;
 seek.style.setProperty('--pct',(val*100/duration).toFixed(3)+'%');
 const second=Math.max(0,Math.ceil(10*(duration-val))/10);
 $('runtime').textContent='0:'+second.toFixed(1).padStart(4,'0');
 updateTitle(time);
}
function stopTick(){
 if(movie.cancelVideoFrameCallback)movie.cancelVideoFrameCallback(loop);
 else cancelAnimationFrame(loop);
}
function tick(now,frame){
 timeBar(frame?.mediaTime ?? movie.currentTime);
 if(previewing&&!movie.paused){
  loop=movie.requestVideoFrameCallback ? movie.requestVideoFrameCallback(tick) : requestAnimationFrame(tick);
 }
}
function setIcon(btn,name){
 btn.querySelector('use').setAttribute('href','#ico-'+name);
}
function playerLabel(run){
 setIcon(play,run?'pause':'play');
 play.querySelector('span').textContent=run?'暂停播放':previewing?'继续播放':'播放电影';
}
function still(){
 if(viewer.open&&viewer.classList.contains('movieview'))viewer.close();
 previewing=false;
 movie.pause();
 card.classList.remove('playing');
 stopTick();
 playerLabel(false);
 timeBar();
}
movie.onended=still;
movie.onseeked=()=>timeBar();
movie.onplay=()=>{
 card.classList.add('playing');
 playerLabel(true);
 stopTick();tick();
};
movie.onpause=()=>{playerLabel(false);stopTick();timeBar()};
play.onclick=async()=>{
 if(!movie.paused){movie.pause();return}
 if(!previewing||movie.currentTime>=duration-.009)movie.currentTime=0;
 previewing=true;
 const token=version;
 try{await movie.play()}catch(e){if(token!==version)return;still();setState("当前浏览器没能播放视频。仍可保存高清贺卡。",'fail')}
};
last.onclick=async()=>{
 if(busy)return;
 previewing=true;
 card.classList.add('playing');
 movie.currentTime=15.24;
 if(innerWidth<=760)card.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
 const token=version;
 try{await movie.play();timeBar()}catch{if(token!==version)return;still();setState('无法播放片尾，仍可保存图片或动图。','fail')}
};
sound.onclick=()=>{
 movie.muted=!movie.muted;
 setIcon(sound,movie.muted?'mute':'volume');
 const title=movie.muted?'打开预览声音':'关闭预览声音';
 sound.title=title;sound.setAttribute('aria-label',title);
};
seek.oninput=()=>{
 previewing=true;
 card.classList.add('playing');
 movie.currentTime=Math.min(duration-.034,Number(seek.value));
 playerLabel(!movie.paused);timeBar();
};
function onEdit(){
 for(const toggle of [showTo,showBy])toggle.nextElementSibling.textContent=toggle.checked?'显示':'隐藏';
 if(previewing)still();
 setState(defaultMessage);
 $('length').textContent=note.value.length+' / 24';
 updateTitle();
}
editor.onsubmit=ev=>ev.preventDefault();
writing.addEventListener('input',onEdit);
function showTrain(playShot=false){
 movie.pause();
 previewing=true;
 card.classList.add('playing');
 const film=currentFilm();
 if(movie.src!==film.url){
  version++;
  movie.src=film.url;
 }
 movie.currentTime=playShot?2.5:4.1;
 playerLabel(false);
 if(playShot){
  if(innerWidth<=760)card.scrollIntoView({block:'center'});
  play.click();
 }
 timeBar();
}
setupEffects(showTrain,timeBar,()=>last.click(),setState);
idea.onclick=()=>{
 let i=suggestions.indexOf(note.value);
 note.value=suggestions[(i+1)%suggestions.length];
 onEdit();
};
function save(blob,filename,type){
 if(downloadURL)URL.revokeObjectURL(downloadURL);
 downloadURL=URL.createObjectURL(blob);
 const anchor=document.createElement('a');anchor.href=downloadURL;anchor.download=filename;
 anchor.textContent='再次保存';
 setState(type+'已生成，可将文件直接发给朋友。 ','ok');
 notice.append(anchor);
 anchor.click();
 const file=new File([blob],filename,{type:blob.type});
 if(navigator.share&&navigator.canShare?.({files:[file]})){
  const btn=document.createElement('button');
  btn.type='button';btn.textContent='分享';
  btn.onclick=async()=>{try{await navigator.share({files:[file]})}catch(e){if(e.name!=='AbortError')btn.textContent='请分享已保存的文件'}};
  notice.append(btn);
 }
}
async function makeImage(){
 await poster.decode();
 const canvas=document.createElement('canvas');
 canvas.width=poster.naturalWidth;
 canvas.height=poster.naturalHeight;
 const ctx=canvas.getContext('2d',{alpha:false});
 ctx.drawImage(poster,0,0);
 drawCover(ctx);
 lettering(ctx,values());
 const b=await new Promise(y=>canvas.toBlob(y,'image/jpeg',.965));
 if(!b)throw new Error('无法生成图片');
 return b;
}
jpg.onclick=async()=>{
 if(busy)return;
 locked(true);
 try{still();save(await makeImage(),label()+'.jpg','贺卡')}
 catch{setState('图片暂未生成，请稍后再试。','fail')}
 finally{locked(false)}
};
async function zoom(){
 if(busy)return;
 if(previewing){
   viewer.classList.add('movieview');
   viewer.showModal();updateBigger();return;
 }
 viewer.classList.remove('movieview');
 if(zoomURL)URL.revokeObjectURL(zoomURL);
 try{
  zoomURL=URL.createObjectURL(await makeImage());
  viewer.querySelector('img').src=zoomURL;
  viewer.showModal();
 }catch{setState('图片暂未生成，请稍后再试。','fail')}
}
card.onclick=zoom;
enlarged.onclick=()=>play.click();
$('dismiss').onclick=()=>viewer.close();
viewer.onclick=e=>{if(e.target===viewer)viewer.close()};
function locked(value){
 busy=value;formats.forEach(btn=>btn.disabled=value);
 $('effects').disabled=last.disabled=writing.disabled=jpg.disabled=gif.disabled=mp4.disabled=seek.disabled=play.disabled=value;
 card.setAttribute('aria-busy',String(value));
 if(!value)mp4.querySelector('span').textContent="导出电影";
}
async function exportMovie(info){
 if(!globalThis.VideoEncoder||!globalThis.VideoDecoder)throw Error('WebCodecs');
 const source=new Input({source:new BufferSource(currentFilm().data),formats:[MP4]});
 let output;
 try{
  const vt=await source.getPrimaryVideoTrack(),at=await source.getPrimaryAudioTrack();
  if(!vt||!at||!(await vt.canDecode()))throw Error('avc decoder');
  const canvas=document.createElement('canvas');
  canvas.width=await vt.getDisplayWidth();
  canvas.height=await vt.getDisplayHeight();
  const bitrate=4380000;
  if(!await canEncodeVideo('avc',{width:canvas.width,height:canvas.height,bitrate}))throw Error('avc encoder');
  const ctx=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
  const audioSrc=new EncodedAudioPacketSource('aac');
  const videoSrc=new CanvasSource(canvas,{codec:'avc',bitrate,keyFrameInterval:2});
  const target=new BufferTarget();
  output=new Output({format:new Mp4OutputFormat({fastStart:'in-memory'}),target});
  output.addVideoTrack(videoSrc,{frameRate:30});
  output.addAudioTrack(audioSrc);
  await output.start();
  const samples=new VideoSampleSink(vt);
  const packets=new EncodedPacketSink(at);
  const config=await at.getDecoderConfig();
  const addMusic=async()=>{
   let first=true;
   for await(const p of packets.packets()){
    if(p.timestamp<-.00001)continue;
    await audioSrc.add(p,first?{decoderConfig:config}:undefined);
    first=false;
   }
   audioSrc.close();
  };
  const addFilm=async()=>{
    let total=0;
    const textLayer=document.createElement('canvas');
    textLayer.width=canvas.width;
    textLayer.height=wide?canvas.height:Math.round(canvas.width*.37);
    const layer=textLayer.getContext('2d');
    let last=false;
    for await(const frame of samples.samples()){
      const elapsed=total/30;
      try{frame.draw(ctx,0,0,canvas.width,canvas.height)}finally{frame.close()}
      decorate(ctx,elapsed);
      if(elapsed>=16.15){
        if(!last){
         layer.clearRect(0,0,textLayer.width,textLayer.height);
         lettering(layer,info,elapsed);
         if(elapsed>=18.19)last=true;
        }
        ctx.drawImage(textLayer,0,0);
      }
      await videoSrc.add(elapsed,1/30,{keyFrame:total%60===0});
      total++;
      if(total%4===0){
       const progress=Math.min(99,Math.floor(100*total/675));
       mp4.style.setProperty('--done',progress+'%');
       mp4.querySelector('span').textContent='生成 '+progress+'%';
      }
    }
    if(total!==675)throw Error('Unexpected frame count: '+total);
    videoSrc.close();
  };
  await Promise.all([addMusic(),addFilm()]);
  await output.finalize();
  return new Blob([target.buffer],{type:'video/mp4'});
 }catch(error){
  try{if(output&&output.state==='started')await output.cancel()}catch{}
  throw error;
 }finally{source.dispose()}
}
mp4.onclick=async()=>{
 if(busy)return;
 still();locked(true);mp4.style.setProperty("--done","0%");
 const msg=values();
 setState('正在本机合成 22.5 秒电影，请保持此页面打开。');
 mp4.querySelector('span').textContent='准备中…';
 try{
  const blob=await exportMovie(msg);
  save(blob,label()+'.mp4','视频');
 }catch(err){
  console.warn('视频导出未完成',err);
  setState('当前浏览器未能导出电影。可用电脑上的 Chrome 或 Edge 重试，或先保存贺卡。','fail');
 }finally{locked(false)}
};
// The train, snow and fireworks occupy the animated region. Re-encode only the caption on frame one.
function makeGif(info){
 const gifData=assets[Number(wide)].gif;
 const W=wide?576:324,H=wide?324:576,offset=768;
 const palette=[];
 for(let i=0;i<256;i++)palette.push(Array.from(gifData.subarray(i*3,i*3+3)));
 const pixels=gifData.slice(offset,offset+W*H);
 const y0=wide?200:Math.round(.21*W),y1=wide?289:Math.round(.329*W);
 const title=Object.assign(document.createElement('canvas'),{width:W,height:y1-y0});
 const ink=Object.assign(document.createElement('canvas'),{width:W*4,height:y1*4});
 const pen=ink.getContext('2d');
 lettering(pen,info);
 const c=title.getContext('2d',{willReadFrequently:true});
 const background=c.createImageData(W,y1-y0);
 for(let i=0;i<background.data.length/4;i++){
   const p=palette[pixels[i+y0*W]];
   background.data.set(p,i*4);background.data[4*i+3]=255;
 }
 c.putImageData(background,0,0);
 c.imageSmoothingQuality="high";
 c.drawImage(ink,0,-y0,W,y1);
 const titleData=c.getImageData(0,0,W,y1-y0).data;
 const patch=applyPalette(titleData,palette.slice(0,255));
 for(let i=0;i<patch.length;i++){
   const j=i*4;
   if(titleData[j]!==background.data[j]||titleData[j+1]!==background.data[j+1]||titleData[j+2]!==background.data[j+2])pixels[y0*W+i]=patch[i];
 }
 const head=GIFEncoder({initialCapacity:123000});
 head.writeFrame(pixels,W,H,{palette,delay:80,repeat:0,dispose:1,transparent:false});
 return new Blob([head.bytes(),gifData.subarray(offset+W*H)],{type:'image/gif'});
}
gif.onclick=()=>{
 if(busy)return;
 try{still();save(makeGif(values()),label()+'.gif','动图')}catch(e){console.warn(e);setState('动图未生成，请先保存贺卡。','fail')}
};
function stars(){
 const sky=$('sky'),ctx=sky.getContext('2d');
 const d=Math.min(2,devicePixelRatio||1),w=innerWidth,h=innerHeight;
 sky.width=w*d;sky.height=h*d;
 ctx.scale(d,d);
 let seed=448;
 const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647};
 for(let i=0;i<w*h/4175;i++){
  let x=rand()*w,y=rand()*h;
  if(x>w*.48&&x<w*.86&&y>h*.12&&y<h*.85)continue;
  ctx.globalAlpha=rand()*.515+.12;
  ctx.fillStyle=i%4===0?'#ffdb95':'#9cbde4';
  const r=.24+rand()**3*1.14;
  ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill();
  if(i%23===0){
   ctx.shadowBlur=9;ctx.shadowColor='#efc77c';ctx.fillStyle='#ffe2a7';diamond(ctx,x,y,2+rand()*4.1);ctx.shadowBlur=0;
  }
 }
}
stars();
window.addEventListener('resize',stars);
onEdit();
