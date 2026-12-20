float markLine(float signedD,float width){
 float aa=max(0.0008,fwidth(signedD)*.78);
 return 1.-smoothstep(width-aa,width+aa,abs(signedD));
}
float petal(vec2 p){
 float al=atan(p.y,p.x);
 float r=length(p);
 vec2 v=vec2(cos(mod(al+.5235988,1.04719755)-.5235988),abs(sin(mod(al+.5235988,1.04719755)-.5235988)))*r;
 float line=v.y;
 float l=abs(v.x-.324-v.y*.826)+max(.0,v.y-.193);
 float m=abs(v.x-.601-v.y*.867)+max(.0,v.y-.336);
 float n=abs(v.x-.784-v.y*.868)+max(.0,v.y-.174);
 return max(min(min(l,m),min(n,line)),r-.959);
}
vec3 frozenDial(vec2 p){
 float r=length(p),angle=atan(p.y,p.x);
 float a=angle-.139*t;
 vec2 tc=p*.033+.27;
 float haze=texture(grain,tc*.32).x*.52+texture(grain,tc).x*.35+texture(grain,p*.002).r*.25;
 float gas=(.6+.4*cos(angle*5.+r*2.69+haze*2.44-t*.38))*(.44+.56*haze);
 vec3 fog=mix(vec3(.0019,.0062,.027),vec3(.006,.089,.167),gas*gas);
 fog+=vec3(.023,.009,.063)*(.6+.4*cos(r*4.1-a*3.1))*haze;
 fog+=vec3(.041,.116,.186)*exp(-abs(r-3.09)*1.21);
 float inner=smoothstep(7.601,8.259,t);
 float outer=smoothstep(7.826,8.956,t);
 float second=markLine(r-3.252,.009)+markLine(r-3.306,.007)+markLine(r-3.73,.013)+markLine(r-3.808,.006);
 float arc=abs(mod(a+.130899694,.26179939)-.130899694);
 float arcl=abs(mod(a+.03272492,.06544985)-.03272492);
 float peak=markLine(arc,.0031)*(1.-smoothstep(.156,.166,abs(r-3.536)));
 float tick=markLine(arcl,.00167)*(1.-smoothstep(.047,.056,abs(r-3.436)));
 float diamond=markLine(abs(r-3.506)+arc*5.88-.139,.011);
 float core=markLine(abs(r-3.506)+arc*5.88,.035);
 float bands=(second*.49+peak*.42+tick*.518+diamond*.821+core*.72)*inner;
 vec3 light=vec3(1.,.514,.106)*bands;
 float angle2=angle+.154*t;
 float slice=abs(mod(angle2+.261799,.523599)-.261799);
 vec2 facet=vec2(cos(slice),sin(slice))*r;
 float star=petal((facet-vec2(5.231,0.))/.837);
 float y=markLine(star,.0151)+.32*exp(-abs(star)*18.);
 float jewel=abs(facet.x-5.186)*.5+facet.y;
 float c=markLine(jewel-.704,.005)*smoothstep(4.2,4.46,r);
 float lace=markLine(r-4.24-.19*cos(angle2*12.),.0068);
 float scallop=markLine(r-4.13-.139*cos(angle2*24.),.008);
 float spread=markLine(r-6.484,.009)+markLine(r-6.58,.007);
 float bloom=exp(-abs(r-4.238)*4.03);
 light+=vec3(.19,.566,.978)*(y*.61+c*.27+lace*.31+scallop*.224+bloom*.057+spread*.49)*outer;
 light+=vec3(1.,.361,.068)*exp(-abs(r-3.252)*14.)*.298*inner;
 return fog+light;
}
