#version 430
uniform sampler2D grain;
uniform mat4 inv;
uniform vec3 eye;
uniform float t;
uniform float yaw;
uniform float px;
in vec2 uv;
out vec4 color;
float noise(vec2 p){return texture(grain,p/512.).r;}
float fbm(vec2 p){
 float s=0.,f=.5;
 for(int i=0;i<6;i++){ s+=f*noise(p);p=mat2(1.65,1.26,-1.26,1.65)*p;f*=.504;}
 return s;
}
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
vec3 starField(vec2 v,float sz,float f){
 vec2 p=v*sz;
 vec2 i=floor(p);
 vec2 f2=fract(p)-.5;
 float n=hash(i+.14);
 vec2 d=f2+.68*(vec2(hash(i),hash(i+12.34))-.5);
 float tw=.66+.34*sin(37.2*n+t*(1.7+hash(i+.8)*1.63));
 float r=(.16+hash(i+33.0)*1.1)*sz*.00056;
 float q=max(r,sz*px*.54);
 float dd=dot(d,d);
 vec3 col=mix(vec3(.43,.76,1.),vec3(1.,.68,.23),n);
 return col*(exp(-dd/(q*q))*.9*min(1.,r*r/(q*q))+.068*exp(-dd/(q*q*15.)))*tw*f*smoothstep(.42,.83,hash(i+.91));
}
void main(){
 vec4 farP=inv*vec4(uv*2.-1.,1.,1.);
 vec3 D=normalize(farP.xyz/farP.w-eye);
 float axis=atan(D.x,-D.z);
 float meridian=atan(-D.x,D.z);
 float locked=1.-smoothstep(3.1,3.81,abs(yaw-3.14159265));
 if(t>=7.49)axis=mod(axis-(6.2831853-yaw)+3.14159265,6.2831853)-3.14159265+(6.2831853-yaw);
 vec2 w=vec2(axis,asin(D.y));
 float h=w.y;
 float f=smoothstep(-.163,.255,h);
 vec3 bg=mix(vec3(.011,.062,.123),vec3(.0025,.0052,.028),f);
 float mist=fbm(vec2(w.x*8.4,w.y*15.)+3.1);
 float night=fbm(w*15.-vec2(.013*t,.0));
 float ml=exp(-pow(4.24*abs(w.y+.08+sin(w.x*1.93+.5)*.174),1.62));
 bg+=pow(mist,2.8)*vec3(.042,.124,.19)*ml;
 bg+=pow(night,4.)*vec3(.014,.058,.18)*2.1;
 float arch=w.y+.077-.13*sin(w.x*4.46+.74+.067*t)-.062*cos(w.x*9.39+2.73-.079*t);
 float line=arch-.024*sin(w.x*21.+.164*t);
 float q=max(line,.0);
 float c=exp(-abs(line)*10.5)*smoothstep(-.057,.025,line);
 float folds=fbm(vec2(w.x*60.+w.y*14.-.77*t,1.6*arch+.2*t));
 bg+=(.22+.78*folds)*vec3(.002,.093,.088)*c;
 bg+=vec3(.028,.008,.061)*exp(-abs(line-.11)*11.)*folds;
 float show=smoothstep(10.12,13.85,t);
 float ic=h-.046-.074*cos(7.16*w.x-.238*t)-.049*sin(w.x*17.+.59*t)-.024*sin(w.x*30.+h*5.5+t*.971);
 float fil=fbm(vec2(156.*w.x-24.*h-.314*t,2.*ic+.17*t));
 float ribbon=exp(-max(ic,.0)*12.4)*smoothstep(-.035,.013,ic);
 float blue=exp(-abs(ic-.109)*9.17)*.51;
 float region=.45+.55*smoothstep(.015,.215,abs(w.x+.071));
 bg+=vec3(.003,.173,.119)*ribbon*show*region*pow(fil*1.47,1.72);
 bg+=vec3(.064,.018,.169)*show*blue*region*(fil*.88+.17);
 vec3 stars=starField(w,62.,.546)+starField(w,119.,.178)+starField(w,30.,1.44);
 bg+=stars*(.35+.65*smoothstep(-.155,.12,h));
 float mountain=-.145+.061*cos(w.x*11.+.8)+.024*cos(22.*w.x)+.089*(fbm(vec2(w.x*30.,.5))-.5);
 bg=mix(bg,vec3(.006,.033,.071)*(.8+mist*.37),1.-smoothstep(mountain-.007,mountain+.008,h));
 bg=mix(bg,vec3(.013,.049,.092),1.-smoothstep(-.301,-.18,h));
 color=vec4(bg,1.);
}
