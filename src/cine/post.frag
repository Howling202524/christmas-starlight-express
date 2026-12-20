#version 430
uniform sampler2D scene;
uniform sampler2D bloom0;
uniform sampler2D bloom1;
uniform sampler2D bloom2;
uniform sampler2D bloom3;
uniform sampler2D bloom4;
uniform float t;
uniform float exposure;
in vec2 uv;
out vec4 color;
float hash(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
vec3 aces(vec3 c) {
 return clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
}
vec3 srgb(vec3 rgb){
 return mix(12.92*rgb,1.055*pow(rgb,vec3(1./2.4))-.055,step(.0031308,rgb));
}
#include INK
#include LENS
void main(){
 vec3 c=dash(uv,texture(scene,uv).rgb);
 vec3 b0=texture(bloom0,uv).rgb,b1=texture(bloom1,uv).rgb,b2=texture(bloom2,uv).rgb,b3=texture(bloom3,uv).rgb,b4=texture(bloom4,uv).rgb;
 vec3 glow=b0*.094+b1*.127+b2*.149+b3*.138+b4*.197;
 vec2 p=(uv-.5)*(ratio>1.?vec2(1.057,1.309):vec2(1.45,1.13));
 float vig=1.-mix(.647,.474,smoothstep(5.,13.,t))*dot(p,p);
 float night=smoothstep(4.3,8.5,t);
 c*=mix(vec3(.812,.826,.996),vec3(.987,.951,1.),night);
 c=(c+glow*.237)*vig*exposure+filmOptic(uv);
 c=c*vec3(1.025,.984,.967)+vec3(.0013,.0032,.0121)*(.89-.64*night);
 c+=vec3(.006,.024,.029)*(1.-smoothstep(.0,.106,max(c.r,max(c.b,c.g))))*(1.-night)*.377;
 
 c=aces(c);
 float lum=dot(c,vec3(.2126,.7152,.0722));
 c=mix(vec3(lum),c,mix(.983,1.038,night));
 c=srgb(max(c,0.));
 c+=vec3(.007,.009,.024)*pow(1.-lum,3.);
 c=typeface(c,uv);
 c+=(hash(gl_FragCoord.xy)-.5)*.005;
 color=vec4(c,1.);
}
