#version 430
in vec2 q;
in vec4 ink;
in vec2 data;
in float kind;
out vec4 color;
uniform sampler2D grain;
const float PI=3.14159265;
float noise(vec2 p){return texture(grain,p/512.).g;}
float sat(float f){return clamp(f,0.,1.);}
float sq(float x){return x*x;}
float ice(vec2 q){
 float d=length(q);
 float a=abs(mod(atan(q.y,q.x)+PI/6.,PI/3.)-PI/6.);
 vec2 p=vec2(cos(a),sin(a))*d;
 float line=abs(p.y);
 float b=abs(p.x-.54-p.y*.84)+max(0.,p.y-.28);
 float c=abs(p.x-.32-p.y*.84)+max(0.,p.y-.17);
 return 1.-smoothstep(.015,.091,max(min(line,min(b,c)),d-.89));
}
void main(){
 int k=int(kind+.5);
 float l2=dot(q,q);
 float d=sqrt(l2);
 vec3 c=ink.rgb;
 float a=ink.a;
 float g=0.;
 if(k==0){
   g=exp2(-8.3*l2)+.29*exp2(-23.92*l2);
 }else if(k==1){
   g=(.71*exp2(-6.21*l2)+.29*(1.-smoothstep(.237,.63,d)));
 }else if(k==2){
   g=ice(q)*.73+.26*exp2(-4.*l2);
 }else if(k==3 || k==4){
   vec2 p=abs(q);
   float flr=max(p.x,p.y);
   float ray=(.047+flr*flr*1.73);
   float crossBeam=exp(-min(p.x,p.y)*84.*sqrt(ray))*pow(1.-sat(flr),2.);
   vec2 u=abs(vec2(q.x-q.y,q.x+q.y))*.707;
   float small=exp(-min(u.x,u.y)*121.)*sq(max(0.,1.-max(u.x,u.y)*2.));
   g=exp2(-69.*l2)*.21+exp2(-426.*l2)+crossBeam*.89+small*.342;
   if(k==4)g+=.33*exp2(-14.4*l2);
 }else if(k==5){
   g=exp2(-5.8*q.y*q.y)*.93;
 }else if(k==6){
   g=exp2(-7.8*q.y*q.y)*.95;
 }else if(k==7){
   float tr=data.x*.087;
   vec2 coord=q*3.45+data.y;
   float ramp=.55*noise(coord+tr)+.25*noise(coord*2.3-tr)+.2*noise(coord*4.6+tr);
   g=smoothstep(.0,.67,1.-d+.68*(ramp-.5))*ramp;
 }else if(k==8){
   g=(1.-smoothstep(.48,.96,d))*(.55+.154*smoothstep(.51,.756,d))+.21*exp2(-4.5*l2);
 }else if(k==9){
   float th=atan(q.y,q.x);
   float fan=pow(.5+.5*cos(12.*th+.285*data.x),5.)*.67+pow(.5+.5*cos(27.*th-.421*data.x),3.)*.27+.36*sq(.5+.5*cos(43.*th+data.x));
   g=exp(-5.67*d)*fan*smoothstep(1.,.71,d)*smoothstep(.052,.241,d);
 }
 color=vec4(c*g,a*g);
}
