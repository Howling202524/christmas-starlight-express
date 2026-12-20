#version 430
uniform mat4 vp;
uniform mat4 world;
in vec3 vert;
in vec3 norm;
in vec3 col;
in vec2 tex;
in vec3 prop;
out vec3 P,N,C,M;
out vec2 uv;
void main(){
 vec4 p=world*vec4(vert,1.);
 P=p.xyz;
 N=mat3(world)*norm;
 C=col;
 M=prop;
 uv=tex;
 gl_Position=vp*p;
}
