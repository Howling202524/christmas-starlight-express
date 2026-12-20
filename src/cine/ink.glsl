uniform sampler2D letters;
uniform sampler2D stroke;
uniform vec3 lettering;
uniform float caption;
float sshape(float a){a=clamp(a,0.,1.);return a*a*(3.-2.*a);}
float glitter(vec2 p,float r){
 vec2 a=abs(p/r);
 float l=length(a);
 float pulse=exp(-min(a.x*114.,a.y*138.)*sqrt(.1+l))*pow(1.-min(l,1.),2.49);
 return pulse+exp(-l*l*36.)*.652+exp(-l*l*3.81)*.201;
}
vec3 typeface(vec3 sky,vec2 p){
 float t=t-6.25;
 vec2 co=vec2((p.x-.5)/lettering.y+.5,((1.-p.y)*lettering.x-lettering.z)/lettering.y);
 if(co.y>.392||co.y<-.026||t<8.36)return sky;
 vec2 q=co*vec2(1.,8./3.);
 vec3 mask=texture(letters,q).rgb;
 float edge=-.104+1.225*sshape((t-8.52)/2.26);
 float gleam=(t-11.04)*.48;
 float h=co.y;
 float x=co.x;
 float cut=x-(h-.14)*.312;
 float v=1.-smoothstep(edge-.031,edge+.038,cut);
 float v1=sshape((t-10.01-.48*x)/.842)*caption;
 float v2=sshape((t-9.225-.29*x)/.85);
 float sparks=glitter((co-vec2(.078,.124))*vec2(1.,.79),.046)*(.59+.46*sin(t*2.53))+
 glitter((co-vec2(.918,.119))*vec2(1.,.79),.051)*(.61+.41*cos(2.26*t));
 vec3 layer=vec3(mask.r*v,mask.g*v1,mask.b*mix(v2,v1,step(.215,h)));
 float line=texture(stroke,vec2(clamp(edge,.0,1.),.5)).x;
 vec2 tip=vec2(edge+.312*(line-.14),line);
 float write=smoothstep(.056,.151,edge)*(1.-smoothstep(.866,.939,edge));
 float flare=glitter((co-tip)*vec2(1.,.886),.067)*2.8*write;
 float z=smoothstep(.022,.228,h);
 float thin=exp(-pow(abs((h-.105)*32.),2.));
 vec3 yellow=vec3(1.,.56,.152);
 vec3 shine=vec3(1.,.85,.52);
 float sheen=exp(-pow(abs((cut-gleam)*7.5),2.))*1.25;
 float salt=hash(gl_FragCoord.xy*.421+.31);
 vec3 gilt=mix(vec3(1.,.623,.236),vec3(1.,.932,.691),.31+.32*thin+.281*cos(z*7.3)+.102*salt);
 float grad=(mask.r-texture(letters,q-vec2(.00092,.0032)).r);
 gilt+=.159*grad;
 gilt=mix(gilt,vec3(1.,.969,.83),clamp(1.41*sheen,0.,1.));
 vec3 white=vec3(1.,.93,.822);
 vec3 textC=layer.r*gilt+layer.g*white+layer.b*vec3(1.,.799,.412);
 float alpha=clamp(dot(layer,vec3(1.)),0.,1.);
 float light=0.;
 for(int j=0;j<4;j++){
  vec3 bl=textureLod(letters,q,2.8+float(j)*1.06).rgb;
  light+=dot(bl,vec3(v,v1,.45*mix(v2,v1,step(.21,h))));
 }
 sky*=1.-.419*min(1.,light)*(.7+.3*v1);
 sky+=yellow*(light*.088+sparks*.397*v2);
 vec3 colored=sky*(1.-alpha)+textC;
 colored+=shine*(flare+.24*v*sheen*light);
 return colored;
}
