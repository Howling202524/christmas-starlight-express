const fs=require('fs'), cp=require('child_process'), {GIFEncoder,quantize,applyPalette}=require('gifenc');
const ff=cp.execFileSync('python',['-c','import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())'],{encoding:'utf8'}).trim();
const wide=process.argv[2]==='wide';
const w=wide?576:+(process.argv[2]||324),h=wide?324:Math.round(w*16/9),n=80,step=w*h*4;
const data=cp.execFileSync(ff,['-v','error','-i',wide?'wideloop.mp4':'plainloop.mkv','-vf','scale='+w+':'+h+':flags=lanczos','-pix_fmt','rgba','-f','rawvideo','-'],{maxBuffer:1024*1024*150});
const picks=Buffer.concat([0,5,13,25,33,40,47,64,72].map(i=>data.subarray(i*step,i*step+step)));
const palette=quantize(new Uint8Array(picks),255);
let a = 57;
const data8=new Uint8Array(1<<18);
const qcolors=palette.map(([r,g,b])=>[r,g,b]);
for(let color=0;color<data8.length;color++){
 let r=(color>>12)*4+1.5,g=(color>>6&63)*4+1.5,b=(color&63)*4+1.5;
 let best=Infinity,n=0;
 for(let i=0;i<qcolors.length;i++){
  let ci=qcolors[i];let d=(ci[0]-r)**2*.88+(ci[1]-g)**2*1.39+(ci[2]-b)**2*.73;
  if(d<best){best=d;n=i;}
 }
 data8[color]=n;
}
function mapPal(pix){
 const nw=new Uint8Array(w*h);
 const order=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
 for(let k=0,j=0;k<nw.length;k++,j+=4){
  const r=pix[j],g=pix[j+1],b=pix[j+2];
  let d=(order[(k%w)&3|((k/w&3)<<2)]-7.5)*.064*(b>r+18&&g>r?10.3:5.7);
  const idx=(Math.max(0,Math.min(255,r+d*.66))>>2)<<12|(Math.max(0,Math.min(255,g+d))>>2)<<6|(Math.max(0,Math.min(255,b+d*1.16))>>2);
  nw[k]=data8[idx];
 }
 return nw;
}

const copy=palette.map(a=>a.slice());
copy.push([0,0,0]);
const pal=palette.flat();
const colors=new Uint8Array(pal);
const encoders=[10].map(th=>({th,g:GIFEncoder({initialCapacity:3000000}),prev:new Uint8Array(step),prevI:new Uint8Array(w*h)}));
for(let k0=-n;k0<n;k0++){ const i=(k0+n)%n;
 const x=new Uint8Array(data.subarray(i*step,(i+1)*step));
 const idx=mapPal(x);
 for(const {th,g,prev,prevI} of encoders){
  const e=idx.slice();
  for(let k=0,j=0;k<e.length;k++,j+=4){
   const dr=x[j]-prev[j],dg=x[j+1]-prev[j+1],db=x[j+2]-prev[j+2];
   const dMax=Math.max(Math.abs(dr),Math.abs(dg),Math.abs(db));
   const dRgb=dr*dr*.28+dg*dg*.565+db*db*.155;
   let gate=th*(k>w*h*.771?.655:1.);
   if(k0!==-n && ((dMax<gate*1.56&&dRgb<gate*gate) || prevI[k]===idx[k])){e[k]=255;continue}
   prev[j]=x[j];prev[j+1]=x[j+1];prev[j+2]=x[j+2];prevI[k]=idx[k];
  }
  if(k0<0)continue; if(!i){e.set(prevI);fs.writeFileSync('firstpix.bin',prevI)}else if(wide){for(let y=200;y<289;y++)e.fill(255,y*w,y*w+299)}else{e.fill(255,Math.round(w*.21)*w,Math.round(w*.329)*w);}g.writeFrame(e,w,h,{palette:i?undefined:copy,delay:80,dispose:1,repeat:0,transparent:i>0,transparentIndex:255});if(k0===0)fs.writeFileSync('header.bin',g.bytes());
 }
}
for(const {g,th} of encoders){
 g.finish();
 const title='cycle-'+w+'-'+th+'.gif';
 fs.writeFileSync('editor-base.gif',g.bytesView());fs.writeFileSync(wide?'wide-editor.bin':'editor-gif.bin',Buffer.concat([new Uint8Array(copy.flat()),fs.readFileSync('firstpix.bin'),g.bytes().subarray(fs.statSync('header.bin').size)]));console.log(title,g.bytesView().length);
}




