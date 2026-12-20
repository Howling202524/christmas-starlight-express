#version 430
in vec3 P;
in vec3 shape;
in vec4 glow;
in vec4 extra;
out vec2 q;
out vec4 ink;
out vec2 data;
out float kind;
uniform mat4 vp;
uniform vec3 eye;
uniform vec2 canvas;
uniform float t;
uniform float zoom;
void main(){
 vec2 quad=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 quad=vec2(gl_VertexID & 1,(gl_VertexID>>1)&1)*2.-1.;
 q=quad;
 vec4 center=vp*vec4(P,1.);
 vec2 scale=vec2(canvas.y/canvas.x,1.)*(zoom*.5);
 float angle=shape.z;
 vec2 dim=shape.xy;
 float intens=1.;
 float x=extra.w;
 kind=x;
 ink=glow;
 data=vec2(t,extra.x);
 if(x==5. || x==6.){
   vec4 end=vp*vec4(extra.xyz,1.);
   vec2 d=(end.xy/end.w-center.xy/center.w)/scale;
   float len=length(d);
   if(len<.0000001)d=vec2(1.,0.);
   vec2 n=normalize(vec2(-d.y,d.x));
   float a=quad.x*.5+.5;
   center=mix(center,end,a);
   center.xy+=n*quad.y*mix(dim.x,dim.y,a)*scale;
   center.xy+=normalize(d)*quad.x*.29*mix(dim.x,dim.y,a)*scale;
   intens=max(.0,min(1.,len*canvas.y*3.));
   q.x=a;
 }else{
   float spread=1.;
   if(x==1.||x==2.){
    float px=dim.x*scale.y*canvas.y*.5/center.w;
    spread=max(1.,.83/max(.005,px));
    if(px>0.)intens*=min(1.,px/.83);
   }
   mat2 R=mat2(cos(angle),sin(angle),-sin(angle),cos(angle));
   center.xy+=scale*(R*(q*dim))*spread;
 }
 ink*=intens;
 gl_Position=center;
}
