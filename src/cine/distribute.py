from pathlib import Path
import imageio_ffmpeg as ffmpeg
import subprocess,os,sys,time
ff=ffmpeg.get_ffmpeg_exe()
def writeFilm(src,output,kbps,fps=60,title='圣诞星光列车 · 电影版',audioK=192,filter0=''):
 start=time.time()
 base=[ff,'-hide_banner','-loglevel','warning','-nostdin','-y','-threads','3','-i',src,'-i','score-b.wav','-map','0:v:0']
 if filter0:base+=['-vf',filter0]
 opts=['-c:v','libx264','-threads','6','-b:v',str(kbps)+'k','-maxrate',str(2*kbps)+'k','-bufsize',str(2*kbps)+'k','-pix_fmt','yuv420p','-profile:v','high','-level','4.2' if fps==60 else '4.1','-preset','slow','-x264-params','aq-mode=3:aq-strength=0.83:bframes=4:ref=4:deblock=-1,-1:rc-lookahead=58:colorprim=bt709:transfer=bt709:colormatrix=bt709','-g',str(2*fps),'-keyint_min',str(fps//2),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-passlogfile','distribution-'+str(kbps)]
 audio=['-map','1:a:0','-c:a','aac','-b:a',str(audioK)+'k','-ar','48000','-ac','2','-af','volume=-1.45dB']
 meta=['-t','22.5','-metadata','title='+title,'-metadata','comment=把这一树的好运，都送给你','-movflags','+faststart+write_colr']
 print("pass one",src,kbps,flush=True)
 subprocess.run(base+opts+['-pass','1','-an','-f','null','-'],check=True)
 print("pass two",round(time.time()-start,1),flush=True)
 subprocess.run(base+opts+['-pass','2']+audio+meta+[output],check=True)
 print('exported',output,round(Path(output).stat().st_size/1e6,3),'MB in',round(time.time()-start,1),flush=True)
if __name__=='__main__':
 option=sys.argv[1] if len(sys.argv)>1 else 'portrait'
 if option=='portrait':
  writeFilm('portrait-master.mp4','圣诞星光列车·电影版.mp4',8304)
  writeFilm('portrait-blank.mp4','cinebase.mp4',3390,30,audioK=160)
 elif option=='wide':
  writeFilm('landscape-master.mp4','圣诞星光列车·宽银幕版.mp4',7650,30)
 elif option=='phone':
  writeFilm('portrait-master.mp4','small.mp4',3420,30,audioK=160,filter0='fps=30,scale=720:1280:flags=lanczos')

