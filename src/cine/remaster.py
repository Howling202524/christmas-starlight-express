import subprocess as sp
from pathlib import Path
import time, sys, json
from distribute import ff
def transcode(dst,bps,mini=False,wide=False,boost=False):
 src='landscape-master.mp4' if wide else 'portrait-master.mp4'
 frames=30 if mini or wide else 60
 tag='-mini' if mini else '-refine'
 pref=[ff,'-hide_banner','-loglevel','warning','-y','-threads','3','-i',src,'-i','score-b.wav','-map','0:v:0']
 filt=['format=yuv420p','setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709']
 if mini:filt=['fps=30','scale=720:1280:flags=lanczos',*filt]
 else:filt=['unsharp=5:5:0.27:3:3:0.09',*filt]
 opts=['-c:v','libx264','-vf',','.join(filt),'-threads','5','-preset','slow','-b:v',f'{bps}k','-maxrate',f'{bps*2}k','-bufsize',f'{bps*2}k','-profile:v','high','-pix_fmt','yuv420p','-level','4.1' if frames==30 else '4.2','-g',str(frames*2),'-keyint_min',str(frames//2),'-passlogfile','trial'+tag+str(bps),
 '-x264-params','aq-mode=1:aq-strength=0.57:me=umh:subme=9:trellis=2:qcomp=0.685:deblock=-1,-1:rc-lookahead=60:bframes=4:b-adapt=2:ref=4:colorprim=bt709:transfer=bt709:colormatrix=bt709']
 out=['-map','1:a:0','-c:a','aac','-ar','48000','-ac','2','-b:a','160k' if mini else '192k','-af','volume=-1.45dB','-metadata','title=圣诞星光列车 · 电影版','-metadata','comment=把这一树的好运，都送给你','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-movflags','+faststart+write_colr','-t','22.5',dst]
 for i in range(2):
  now=time.time()
  sp.run(pref+opts+['-pass',str(i+1)]+(out if i else ['-an','-f','null','-']),check=True)
  print('done',dst,i+1,'elapsed',time.time()-now,flush=True)
 print(dst,Path(dst).stat().st_size,flush=True)
def quality(target,reference,metric,sample=9):
 args=[ff,'-v','error','-nostdin','-threads','2','-i',target,'-threads','2','-i',reference,'-filter_complex',f'[0:v]setpts=PTS-STARTPTS[dist];[1:v]setpts=PTS-STARTPTS[ref];[dist][ref]libvmaf=n_threads=3:n_subsample={sample}:log_fmt=json:log_path={metric}.json','-an','-f','null','-']
 sp.run(args,check=True)
 print(target,json.loads(Path(metric+'.json').read_text())['pooled_metrics']['vmaf'],flush=True)
if __name__=='__main__':
 transcode('spread.mp4',3230,True)
 transcode('sharp.mp4',8310)
 quality('sharp.mp4','portrait-master.mp4','sharp')

