uniform vec4 flareUV;
uniform float speed;
uniform float ratio;
uniform sampler2D grain;
float sq(float a){return a*a;}
float sat(float x){return clamp(x,0.,1.);}
float circle(vec2 q,float r){return 1.-smoothstep(r-.003,r+.003,length(q));}
vec3 reflected(vec2 pos,vec2 dir,float h,float size,vec3 ink){
 vec2 q=pos+dir*h;
 float r=length(q)/size;
 return ink*(.22*exp2(-r*r*1.63)+.117*(1.-smoothstep(.84,1.,r))+.087*exp(-abs(r-.91)*22.));
}
vec3 filmOptic(vec2 coords){
 vec2 scale=vec2(ratio,1.);
 vec2 offset=(coords-flareUV.xy)*scale;
 vec2 pos=(coords-.5)*scale;
 vec2 dir=(flareUV.xy-.5)*scale;
 float r=length(offset);
 float burst=flareUV.w;
 float strength=flareUV.z;
 float wide=.121+burst*.118;
 vec3 c=vec3(0.);
 vec3 warm=vec3(1.,.50,.11),pale=vec3(1.,.78,.41);
 float q=abs(offset.y+.001*offset.x);
 float line=exp(-q*753.)*.427+exp(-q*159.)*.14+exp(-q*38.)*.017;
 vec3 bands=mix(pale,vec3(.17,.449,1.),smoothstep(.015,.321,abs(offset.x)));
 c+=strength*exp(-abs(offset.x)*6.76)*line*bands;
 c+=strength*.191*pale*exp(-r*16.);
 float a=atan(offset.y,offset.x+.0000001);
 float ring=.082+.015*cos(3.13*t);
 float glass=pow(max(.0,cos(a*6.+.241*t)),21.)*.235+pow(max(.0,cos(a*13.+t*.01)),18.)*.151;
 c+=strength*.77*glass*exp2(-16.*r)*pale;
 float edge=smoothstep(.003,.185,length(dir))*(1.-.53*smoothstep(.25,.51,length(dir)));
 c+=vec3(.719,.433,.19)*(.012+.036*glass)*exp(-abs(r-ring)*132.)*strength;
 c+=.457*strength*edge*(reflected(pos,dir,.42,.0131,vec3(.33,.254,.18))+
              reflected(pos,dir,1.21,.038,vec3(.312,.30,.152))+
              reflected(pos,dir,1.92,.096,vec3(.076,.325,.319))+
              reflected(pos,dir,2.29,.182,vec3(.17,.116,.265))+
              reflected(pos,dir,-.37,.0097,vec3(.486,.327,.198)));
 if(burst>.001){
  float detail=pow(sat(.5+.5*cos(33.*a+.08*t)),6.)*.68+pow(sat(.5+.5*cos(59.*a-2.*t)),3.3)*.27;
  c+=burst*warm*(.176+detail)*exp(-r*5.4);
  c+=burst*burst*(pale*4.6*exp(-r*3.56)+warm*.34*exp(-r*.64));
  c+=pale*.115*burst;
 }
 return c;
}
vec3 dash(vec2 orig,vec3 source){
 if(speed<.016)return source;
 vec2 delta=(orig-flareUV.xy)*vec2(1.,1.);
 vec3 lift=vec3(0.);
 float da=.00283*speed;
 for(int i=0;i<10;i++){
  float k=(float(i)+.5)/10.;
  float f=1.-speed*k*.0521;
  lift.r+=texture(scene,flareUV.xy+delta*(f+da)).r;
  lift.g+=texture(scene,flareUV.xy+delta*f).g;
  lift.b+=texture(scene,flareUV.xy+delta*(f-da)).b;
 }
 return mix(source,lift*.10,clamp(length(delta)*speed*2.11,0.,.91));
}
