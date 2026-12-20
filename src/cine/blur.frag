#version 430
in vec2 uv;
out vec4 color;
uniform sampler2D tex;
uniform vec2 dir;
uniform int mode;
void main(){
 vec3 p=vec3(0.);
 vec2 px=1./vec2(textureSize(tex,0));
 if(mode==0){
   for(int i=-1;i<=1;i+=2)
   for(int j=-1;j<=1;j+=2){
    vec3 a=texture(tex,uv+vec2(i,j)*px*.505).rgb;
    float l=max(a.r,max(a.g,a.b));
    p+=a*max(0.,l-.62)/max(.001,l);
   }
   p*=.25;
 }else{
   p=texture(tex,uv).rgb*.227027;
   vec2 u=dir*px;
   p+=(texture(tex,uv+u*1.384615).rgb+texture(tex,uv-u*1.384615).rgb)*.3162162;
   p+=(texture(tex,uv+u*3.230769).rgb+texture(tex,uv-u*3.230769).rgb)*.0702703;
 }
 color=vec4(p,1.);
}
