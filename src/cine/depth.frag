#version 430
in vec2 uv;
uniform sampler2D tex;
uniform sampler2D depth;
uniform vec2 foc;
uniform vec2 size;
uniform vec2 camera;
out vec4 color;
const float near=.025,far=120.;
float z(vec2 p){
 return near*far/(far-(far-near)*texture(depth,p).r);
}
float hsh(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float occ(float a,float r){
 return smoothstep(.0,.29*r,a)*(1.-smoothstep(.056,.29,abs(a)));
}
#include BEAM
void main(){
 float d=z(uv);
 vec3 c=texture(tex,uv).rgb;
 if(d>109.){if(camera.y<2.5)c+=beam(d);color=vec4(c,1.);return;}
 float D=camera.x;
 float coc=abs(d-foc.x)/max(.37,d)*foc.y;
 float marked=1.-texture(tex,uv).a;
 float background=max(marked*.88,smoothstep(D+4.17,D+10.62,d));
 float blur=clamp((background*.0077+.0145*coc-.00178+marked*.0008),0.,.044)*size.x;
 float jitter=hsh(gl_FragCoord.xy+floor(camera.y*811.));
 if(blur>.72){
  vec3 total=c;
  float wt=1.;
  mat2 rot=mat2(-.73736888,-.67549029,.67549029,-.73736888);
  vec2 dir=vec2(cos(6.28*jitter),sin(6.28*jitter));
  const int N=45;
  for(int i=0;i<N;i++){
   dir=rot*dir;
   float r=sqrt((float(i)+.74)/float(N));
   vec2 p=uv+dir*r*blur/size;
   vec3 g=texture(tex,p).rgb;
   float dd=z(p);
   float b=smoothstep(-max(1.1,d*.16),-.083,dd-d);
   if(dd>109.||background<.25)b=1.;
   b*=1.+min(2.7,.71*max(g.r,max(g.g,g.b)))*r;
   total+=g*b; wt+=b;
  }
  c=total/wt;
 }
 if(background>.01){
  c=mix(c,vec3(.007,.027,.073)+c*vec3(.268,.311,.425),background*.845);
 }
 if(d<D+3.33 && marked<.02 && !(camera.y>10.06 && camera.y<12.46 && size.x>size.y && d>D-2.7)){
  float amount=0.;
  mat2 rot2=mat2(-.73941,.673254,-.673254,-.73941);
  vec2 dir2=vec2(cos(6.28*jitter),sin(6.28*jitter));
  for(int i=0;i<10;i++){
    dir2=rot2*dir2;
    float r=.019+.19*pow((float(i)+.18*jitter)/10.,1.34);
    vec2 step2=dir2*r*size.y/(d*.611*size);
    float a=d-z(uv+step2);float b=d-z(uv-step2);
    float amt=occ(a,r)+occ(b,r);
    float tilt=smoothstep(-r*.071,r*.25,a+b);
    amount+=mix(.46,1.,tilt)*amt;
  }
  float w=exp(-amount*.149);
  c*=w+(1.-w)*smoothstep(1.97,5.,max(c.r,max(c.g,c.b)));
 }
 if(camera.y<2.5)c+=beam(d);
 color=vec4(c,1.);
}
