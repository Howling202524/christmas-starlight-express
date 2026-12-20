#version 430
in vec3 P,N,C,M;
in vec2 uv;
out vec4 color;
uniform vec3 eye;
uniform vec3 comet;
uniform vec3 engine;
uniform vec4 illum;
uniform float t;
uniform float yaw;
uniform float rail;
uniform bool isWide;
uniform sampler3D lights;
uniform sampler2D studio;
uniform sampler2D grain;
uniform mat4 lightView;
uniform sampler2DShadow shadowTex;
const float PI=3.14159265;
const vec3 amber=vec3(1.,.448,.095);
const vec3 gold=vec3(1.,.57,.102);
const vec3 whitegold=vec3(1.,.777,.36);
float sq(float x){return x*x;}
float fifth(float x){return x*x*x*x*x;}
float sat(float f){return clamp(f,0.,1.);}
float hsh(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float stage(float y, float a){
 return mix(.064,1.02,smoothstep(-.24,.28,illum.x - y + .043*sin(a*5.0 + t*1.8)));
}
float shadow(vec3 pos,float nl){
 vec3 p=(lightView*vec4(pos,1.)).xyz*.5+.5;
 if(max(abs(p.x-.5),abs(p.y-.5))>.496)return 1.;
 p.z-=.00051+max(.0,1.-nl)*.00095;
 float value=0.;
 vec2 d=vec2(.00068,0.);
 for(int i=-1;i<=1;i++)
 for(int j=-1;j<=1;j++)value+=texture(shadowTex,vec3(p.xy+float(i)*d+float(j)*d.yx,p.z));
 return value*.111111;
}
vec3 env(vec3 R,float l){
 vec2 co=vec2(atan(R.x,R.z)*.15915494+.5,asin(clamp(R.y,-1.,1.))*.31830988+.5);
 return textureLod(studio,co,l).rgb;
}
float flake(vec2 q){
 float d=length(q);
 float a=atan(q.y,q.x);
 a=abs(mod(a+PI/6.,PI/3.)-PI/6.);
 vec2 p=vec2(cos(a),sin(a))*d;
 float line=abs(p.y);
 float y=abs(p.x-.48-p.y*.83)+max(0.,p.y-.25);
 float x=abs(p.x-.285-p.y*.73)+max(0.,p.y-.16);
 return 1.-smoothstep(.024,.053,max(min(line,min(x,y)),d-.79));
}
#include DIAL
void main(){
 int k=int(M.x+.5);
 vec3 E=eye-P;
 float dist=length(E);
 vec3 V=E/dist;
 vec3 n=normalize(N);
 if(dot(n,V)<0.)n=-n;
 float cf=sat(dot(V,n)), F=fifth(1.-cf);
 vec3 R=reflect(-V,n);
 float r=length(P.xz);
 float phi=atan(P.x,P.z);
 if(k==6 && M.y>.5 && r>2.78 && t>7.48 && t<11.25){
   float d0=1.-smoothstep(10.23,11.23,t);
   vec3 starfield=frozenDial(P.xz);
   color=vec4(mix(vec3(.012,.038,.094),starfield,d0),1.-.60*(1.-d0));return;
 }
 float a=stage(P.y,phi);
 vec3 noise=texture(grain,(P.xz+vec2(.75,.69)*P.y)*1.53).rgb;
 vec3 c=C;
 vec3 radiance=vec3(0.);
 float rough=.59,metal=0.,coat=.04;
 float ao=1.;
 vec3 key=normalize(vec3(-.55,.78,.71));
 vec3 back=normalize(vec3(.72,.52,-.48));
 vec3 warm=normalize(vec3(-.61,.26,-.89));
 float nl=dot(n,key);
 float sh=shadow(P,nl);
 vec3 lit=texture(lights,clamp(vec3((P.x+3.)/6.,P.y/7.5,(P.z+3.)/6.),.0,1.)).rgb * a*.49;
 lit*=1.-smoothstep(2.6,3.,r);
 vec3 dcomet=comet-P;
 float ct=dot(dcomet,dcomet);
 vec3 magicLight=vec3(1.0,.34,.033)*illum.z*.296/(.072+ct)*(.39+.61*max(.0,dot(n,normalize(dcomet))));
 vec3 starLight=vec3(1.,.55,.07)*(.004+.103*illum.y)/(.056+sq(r)+sq(P.y-6.744));
 vec3 trainLight=vec3(1.,.38,.1)*.135/(.03+dot(engine-P,engine-P));
 vec3 local=lit+starLight+magicLight+trainLight;
 float br=dot(local,vec3(.21,.72,.07));
 float extra=.0;
 vec3 fogCol=vec3(.062,.174,.293);
 if(k==5){
   float nd=length(P.xz)-.03-2.09*pow(max((6.34-P.y)/5.35,0.),.94);
   ao=.25+.77*smoothstep(-.58,.02,nd);
   c*=.914;
   rough=.74;
   coat=.042;
   radiance+=c*vec3(.084,.145,.175)*(.54+.46*ao);
   radiance+=vec3(.012,.025,.027)*br;
   radiance+=(.011+.11*br)*vec3(.43,.5,.26)*sq(1.-cf)*sh;
 }else if(k==2 || k==11){
   metal=.94;rough=(k==11)?.125:.199;
   coat=(k==11)?.1:.074;
   if(k==11)radiance+=c*(.11+1.46*mix(a,illum.y,step(1.5,M.y)));
 }else if(k==3){
   metal=.72;rough=.158;coat=.141;
   float marking=0.;
   float y=abs(uv.y-.5);
   float stripe=min(abs(y-.121),abs(y-.147));
   float border=1.-smoothstep(.006,.011,stripe);
   vec2 q=vec2(fract(uv.x*6.+.5)-.5,uv.y-.5);
   if(M.y>.5 && M.y<1.5){
    marking=max(border,1.-smoothstep(.031,.042,abs(q.x*.685)+y));
    marking=max(marking,1.-smoothstep(.006,.01,abs(abs(q.x*.43)+y-.085)));
   }else if(M.y>1.5 && M.y<2.5){
    marking=max(border,flake(q*vec2(2.96,8.1)));
   }else if(M.y>2.5 && M.y<3.5){
    float si=fract(uv.x*7.5+uv.y*1.5)-.5;
    marking=1.-smoothstep(.075,.095,abs(si));
   }else if(M.y>3.5){
    float si=fract(uv.x*12.)-.5;
    marking=.48*(1.-smoothstep(.023,.095,abs(si)));
    c*=.85+.15*cos(uv.x*75.398);
    rough=.286;
   }
   c=mix(c,vec3(1.,.59,.158),marking);
   radiance+=c*(.068+.052*br);
   if(M.z>41.){
    float magic=smoothstep(6.727,7.376,t);
    float prime=exp(-sq((t-7.394)/.17));
    float d=length(q*vec2(2.96,8.1));
    float glyph=flake(q*vec2(2.96,8.1));
    float edge=smoothstep(.22,.711,d);
    float seq=smoothstep(edge*.382+.519,edge*.382+.619,magic);
    radiance+=vec3(1.,.473,.042)*(.91*marking*magic+glyph*seq*3.01+prime*5.31*glyph);
    vec3 bulbRef=normalize(comet-P);
    float refl=clamp(dot(R,bulbRef),.0,1.);
    radiance+=vec3(1.,.672,.243)*(.89*pow(refl,32.)+3.3*pow(refl,193.));
    float glitter=smoothstep(.92,.975,texture(grain,(uv*vec2(7.55,3.82))).b);
    radiance+=vec3(1.,.298,.053)*glitter*(.24+refl*.68);
   }
 }else if(k==1 || k==12){
   rough=k==12?.32:.66;
   coat=.046;
   c*=.972+.069*noise.g;
   radiance+=c*(.118+.127*br);
   if(k==12){
    float seam=min(abs(uv.x-.094),abs(.906-uv.x));
    radiance+=vec3(.071,.021,.005)*smoothstep(.012,.004,seam);
   }
   radiance+=mix(c,vec3(1.),.16)*pow(1.-cf,2.45)*.38;
   radiance+=mix(c,vec3(1.),.11)*pow(abs(dot(normalize(vec3(-.29,.77,.87)),n)),8.)*.32;
 }else if(k==9){
   float flicker=.77+.16*cos(M.y*5.+t*3.7)+.115*cos(t*7.7+M.y*2.);
   if(M.z<0.){
    radiance=c*(-M.z)*flicker;
    if(r>2.12 && r<2.94 && P.y>.35 && P.y<1.2){
     float shimmer=.832+.166*sin(P.y*27.+.617)+.054*cos(phi*151.);
     radiance*=shimmer*vec3(1.,.991,.87);
     radiance+=vec3(1.,.628,.276)*.32*pow(max(.0,nl),5.);
    }
   }else{
    radiance=c*(.038+mix(.067,11.77,smoothstep(.20,1.,a))*flicker*(.68+M.z*.71));
    radiance+=c*max(.0,nl)*(.061+.351*flicker)+pow(max(.0,dot(R,key)),7.)*vec3(1.41,1.17,.78)+.24*F*vec3(.76,.68,.46);
    radiance+=smoothstep(.816,.96,cos(M.y*17.+t*1.83))*c*flicker*1.36;
   }
   if(dist>21.)radiance=mix(radiance,vec3(.024,.087,.18),smoothstep(21.,52.,dist)*.46);
   if(isWide && r>3.98 && t>13.9){
     float w=smoothstep(13.906,14.442,t);
     radiance*=mix(1.,.225,w);
     color=vec4(radiance,1.-.61*w);return;
   }
   color=vec4(radiance,1.);return;
 }else if(k==10){
   metal=.87;rough=.115;
   float order=.6+.4*sin(dot(n,vec3(-5.2,6.9,-6.8))+.44*t);
   radiance+=c*(.052+illum.y*(.088+order*.86+M.y*5.));
   radiance+=vec3(.97,.44,.046)*illum.y*pow(max(.0,1.-length(P-vec3(0.,6.744,0.))*1.8),2.14)*1.7;
 }else if(k==4 || k==13){
   metal=(k==4)?.64:.27;coat=.135;rough=.198;
   radiance+=c*.045;
 }else if(k==8){
   float z=fract(uv.y*9.+uv.x+.043*sin(uv.y*9.));
   c=mix(c,vec3(.86,.003,.008),1.-smoothstep(.125,.152,abs(z-.30)));
   c=mix(c,vec3(.95,.025,.023),1.-smoothstep(.021,.043,abs(z-.56)));
   rough=.24;coat=.12;
 }else if(k==6 || k==14){
   c*=.79+.27*noise.r;
   rough=.75;coat=.036;
   if(k==6){
    if(M.y<.5){
      ao=.52+.48*smoothstep(1.29,2.42,r);
      radiance+=c*(vec3(.012,.032,.11)+trainLight*.46);
      float g=smoothstep(.978,1.,noise.r);
      radiance+=vec3(.31,.58,1.)*g*1.2;
    }else{ao=.16;radiance+=vec3(.017,.055,.122);}
   }
 }else if(k==7){
   float x=uv.x,y=uv.y;
   if(M.y<.5){
    float tile=length(fract(uv*5.5)-.5);
    c=mix(c,vec3(.95,.58,.17),1.-smoothstep(.046,.077,tile));
   }else if(M.y<1.5){
    float line=fract((x+y)*5.);
    c=mix(c,c*.58,step(.43,line));
   }else if(M.y<2.5){
    c=mix(c,vec3(1.,.67,.24),flake((fract(uv*2.)-.5)*2.5)*.62);
   }
   rough=.36;coat=.075;
 }else if(k==15){
  rough=.62;coat=.028;
 }else if(k==16){
  ao=.47;
 }
 float hemi=.5+.5*n.y;
 vec3 sky=mix(vec3(.126,.116,.176),vec3(.228,.36,.556),hemi);
 vec3 fill=vec3(.68,.55,.44)*max(.0,dot(n,normalize(vec3(.2,.45,1.))))*.33;
 vec3 keyLight=vec3(1.22,.92,.78)*max(.0,nl)*(.078+.922*sh);
 vec3 rim=vec3(.27,.64,1.)*1.04*pow(sat(dot(n,back)),1.54)+vec3(1.,.47,.215)*.7*sq(sat(dot(n,warm)));
 vec3 diffuse=(sky+fill+keyLight+rim)*ao+local*(.52+.43*ao);
 if(k==5){
  diffuse+=vec3(.19,.48,.77)*pow(1.-cf,1.41)*smoothstep(-.45,.74,dot(n,back))*ao;
 }
 if(k==16)diffuse*=.28;
 if(k==0 && P.y<.37 && r>3.04)diffuse*=.4;
 vec3 albedo=c;
 vec3 base=albedo*diffuse*(1.-metal*.84);
 radiance+=base;
 float hi=rough*rough;
 vec3 h=normalize(key+V);
 float highlight=pow(sat(dot(n,h)),max(2.,2./hi-2.))*min(52.,.95/hi);
 float edgeHi=pow(sat(dot(n,normalize(back+V))),16./sqrt(hi));
 vec3 f0=mix(vec3(coat),albedo,metal);
 vec3 fres=mix(f0,vec3(.99),F*.78);
 vec3 spec=fres*(vec3(1.,.795,.611)*highlight*sh+vec3(.41,.65,1.)*edgeHi*2.4);
 spec*=.71*ao;
 if(rough<.56 || metal>.1){
  vec3 ref=env(R,1.326+rough*rough*7.)*.429;
  float glow=.472+.528*a;
  spec+=ref*glow*(fres*(.66+.23*metal)+vec3(coat*.43))*(1.0-rough*.6);
  spec+=c*local*.29;
  if(k==3 || k==13 || k==2 || k==4){
   float s=max(0.,R.y);
   spec+=vec3(.75,.825,.91)*coat*F*(.39+s);
   vec3 hole=normalize(vec3(-.32,.77,.57));
   spec+=vec3(1.,.93,.75)*pow(max(.0,dot(R,hole)),193.)*.98;
  }
 }else{
  spec+=F*vec3(.090,.153,.22)*ao*.39;
 }
 radiance+=spec;
 if(k==16 || P.y<-.59 && r>3.1){
  float f=clamp((dist-17.)*.022,0.,.74);
  radiance=mix(radiance*vec3(.51,.71,.96),fogCol*.57,f);
 }else{
  float fog=.72*smoothstep(23.,52.,dist);
  radiance=mix(radiance,fogCol*.54,fog);
 }
 if(P.y<.13 && P.y>-.05 && r>1.4){
   float angle=mod(phi-rail+.5*3.14159265,6.2831853)-1.57079632;
   float contact=smoothstep(-1.61,-1.34,angle)*(1.-smoothstep(.19,.36,angle));
   radiance*=mix(vec3(1.),vec3(.24,.268,.35),contact*exp(-sq((r-2.554)*2.99)));
   radiance+=vec3(.136,.065,.019)*exp(-sq((r-2.55)*3.52)-sq((angle-.294)*6.521));
  }
  if(r<2.6 && P.y>.79){
    float lampShade=mix(.689,1.,smoothstep(.1,1.,a));
    radiance*=mix(vec3(.735,.85,1.)*lampShade,vec3(1.),smoothstep(.071,.96,a));
  }
  if(t<4.45 && r<3.09){
    float blue=smoothstep(.46,.98,1.-cf)*smoothstep(-.61,.49,n.y);
    radiance+=vec3(.062,.176,.269)*blue*.81;
    radiance+=vec3(.33,.114,.023)*sq(sat(dot(R,normalize(vec3(.73,.19,-.55)))))*.28;
   }
   if(k==10 && t>11.68){
    float keySweep=smoothstep(12.002,13.022,t);
    float cut=.4+.6*sq(sin(dot(n,vec3(3.,5.,1.8))-3.41*t));
    radiance+=cut*vec3(1.,.526,.091)*keySweep*.36;
   }
   if(isWide && t>10.9 && r>3.045){
    float w=smoothstep(10.9,11.24,t)*smoothstep(3.045,3.36,r);
    float lights=exp(-abs(r-3.)*1.748);
    float grain0=texture(grain,P.xz*.138).r;
    float b=texture(grain,P.xz*.006).z;
    vec3 mist=vec3(.008,.027,.068)+vec3(.019,.042,.084)*b*b;
    float grade=.456+.542*pow(sat(n.y),3.);
    if(k==6 && M.y>.5){
     radiance=mix(radiance,(mist*(.956+grain0*.152)+vec3(.095,.076,.056)*lights*lights)*grade+vec3(.048,.079,.104)*smoothstep(.06,.625,P.y)*max(.1,n.y),w);
    }else{
     radiance=mix(radiance,mix(radiance,mist*.464,.31),w);
    }
    color=vec4(radiance,1.-w*.824*smoothstep(3.46,6.412,r));return;
   }
   color=vec4(max(radiance,vec3(0.)),1.);
}
