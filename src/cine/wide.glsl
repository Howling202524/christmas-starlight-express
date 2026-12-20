uniform float caption;
uniform sampler2D letters;
uniform sampler2D stroke;
float streak(vec2 p,float scale){
 p/=scale;
 float d=length(p);
 float a=exp(-min(abs(p.x),abs(p.y))*96.*sqrt(.097+d))*pow(max(1.-d,0.),2.258);
 return a+exp(-d*d*42.)*.529+exp(-d*d*5.27)*.134;
}
vec3 typeface(vec3 sky,vec2 uv){
 if(t<14.196)return sky;
 vec2 p=vec2(uv.x,1.-uv.y);
 float pop=smoothstep(14.196,15.671,t);
 float grade=1.-smoothstep(.368,.596,p.x);
 vec3 navy=vec3(.009,.047,.133)+.25*sky;
 sky=mix(sky,navy,grade*.742*pop);
 if(p.x>.536)return sky;
 float focus=1.-smoothstep(.366,.573,p.x);
 float top=mix(.107,.416,smoothstep(14.881,16.12,t));
 float bottom=mix(.046,.514,smoothstep(15.944,17.481,t));
 float a=1.-smoothstep(top-.011,top+.013,p.x-(p.y-.301)*.097);
 float b=1.-smoothstep(bottom-.011,bottom+.013,p.x-(p.y-.51)*.097);
 float c=caption*smoothstep(16.944+p.x*.582,17.746+p.x*.582,t);
 float d=mix(smoothstep(15.089,16.274,t),c,smoothstep(.593,.663,p.y));
 vec4 reveal=vec4(a,b,c,d);
 vec4 mask=texture(letters,p)*reveal;
 float alpha=clamp(dot(mask,vec4(1.)),0.,1.);
 float y=texture(stroke,vec2(top,.25)).x;
 float z=texture(stroke,vec2(bottom,.75)).x;
 float g1=streak((p-vec2(top+.097*(y-.301),y))*vec2(1.778,1.),.101);
 float g2=streak((p-vec2(bottom+.097*(z-.51),z))*vec2(1.778,1.),.103);
 float flash=g1*smoothstep(.116,.152,top)*(1.-smoothstep(.364,.389,top))+g2*smoothstep(.062,.088,bottom)*(1.-smoothstep(.441,.482,bottom));
 float shimmer=exp(-pow(abs((p.x-.194*(p.y-.4)-(t-17.949)*.261)*19.),2.));
 float grad=.38+.198*cos(33.126*p.y)+.177*cos(p.y*63.17)+.104*hash(gl_FragCoord.xy*.221);
 vec3 gold=mix(vec3(1.,.621,.246),vec3(1.,.953,.82),grad);
 gold+=vec3(1.,.664,.251)*.115*(mask.r+mask.g-dot(texture(letters,p+vec2(.00081,.0008)).rg,vec2(a,b)));
 gold=mix(gold,vec3(1.,.978,.837),shimmer*.987);
 float light=0.;
 for(int j=0;j<4;j++){
  light+=dot(textureLod(letters,p,3.35+float(j)*1.23),reveal);
 }
 sky*=1.-.45*min(1.,light);
 sky+=vec3(1.,.437,.092)*light*.087;
 vec3 ink=gold*(mask.r+mask.g)+vec3(1.,.944,.835)*mask.b+vec3(1.,.814,.512)*mask.a;
 float glint=streak((p-vec2(.109,.319))*vec2(1.78,1.),.089)*(.615+.381*cos(2.47*t));
 glint+=streak((p-vec2(.397,.324))*vec2(1.78,1.),.089)*(.513+.465*sin(2.166*t));
 return sky*(1.-alpha)+ink+vec3(1.,.739,.289)*(2.681*flash+.434*glint*d+light*shimmer*.129);
}
