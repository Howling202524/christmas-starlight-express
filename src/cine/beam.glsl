uniform vec3 lightPos,lightFwd,viewPos;
uniform mat4 inv;
vec3 beam(float d){
 vec4 sampleP=inv*vec4(uv*2.-1.,.5,1.);
 vec3 ray=normalize(sampleP.xyz/sampleP.w-viewPos);
 vec3 v=viewPos-lightPos;
 float start=max(0.,length(v)-2.14);
 float end=min(length(v)+.165,d*1.091);
 float dust=hsh(gl_FragCoord.xy+camera.y);
 float illum=0.;
 for(int j=0;j<21;j++){
  float u=(float(j)+dust)/21.;
  vec3 p=v+ray*mix(start,end,u);
  float dl=dot(p,lightFwd);
  float dy=max(.0,dot(p,p)-dl*dl);
  float width=.056+max(0.,dl)*.236;
  float value=exp(-dy/(width*width*1.36))*(1.-smoothstep(1.287,2.71,dl));
  value*=smoothstep(-.01,.012,dl)/(.21+.596*max(.0,dl));
  illum+=value;
 }
 return vec3(1.,.493,.135)*illum*max(.0,end-start)/21.*.241;
}
