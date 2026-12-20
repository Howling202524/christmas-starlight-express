#version 430
uniform mat4 vp;
uniform vec3 eye;
uniform float t;
in vec3 position,normal,origin,angle,ink,dims;
out vec3 shade;
mat2 spin(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 turn(vec3 a){
 a.xy=spin(angle.z)*a.xy;
 a.yz=spin(angle.y)*a.yz;
 a.zx=spin(angle.x)*a.zx;
 return a;
}
void main(){
 vec3 p=origin+turn(position)*dims.x;
 vec3 n=turn(normal),v=normalize(eye-p);
 if(dot(n,v)<0.)n=-n;
 vec3 r=reflect(-v,n);
 vec3 key=normalize(vec3(-.6,1.,.3));
 float spec=pow(clamp(dot(r,key),0.,1.),17.);
 vec3 other=normalize(vec3(.43,-.62,1.));
 float moon=pow(clamp(dot(r,other),0.,1.),21.);
 shade=ink*(vec3(.37,.31,.27)+1.46*max(.0,dot(n,key))+dims.y*1.661+5.7*spec)+vec3(.35,.7,1.)*moon*3.877;
 gl_Position=vp*vec4(p,1.);
}
