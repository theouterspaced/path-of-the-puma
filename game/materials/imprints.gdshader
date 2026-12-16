shader_type spatial;
render_mode depth_draw_never,cull_disabled,unshaded,shadows_disabled;
uniform vec3 contact_shift=vec3(.0);
uniform vec4 bevel=vec4(0.,.7,.714,1.);
uniform sampler2D earth:filter_linear_mipmap,repeat_enable;
varying vec2 address0;
varying vec2 eye_slope;
varying vec4 params;
varying vec2 side_light;
varying vec2 instance_offset;
void vertex() {
 params=INSTANCE_CUSTOM;
 address0=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
 vec3 ex=MODEL_MATRIX[0].xyz;
 vec3 ez=MODEL_MATRIX[2].xyz;
 vec3 eye=CAMERA_POSITION_WORLD-(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 eye_slope=vec2(dot(normalize(ex),eye),dot(normalize(ez),eye))/max(.026,dot(normalize(MODEL_MATRIX[1].xyz),eye));
 side_light=vec2(dot(normalize(ex),bevel.xyz),dot(normalize(ez),bevel.xyz));
 instance_offset=fract(MODEL_MATRIX[3].xz*52.731)*39.;
 // Slide just the soft contact patches along their local ground planes.
 if(params.z>.5 && params.z<1.5){
  VERTEX.x+=dot(ex,contact_shift)/max(.0001,dot(ex,ex));
  VERTEX.z+=dot(ez,contact_shift)/max(.0001,dot(ez,ez));
 }
}
// A rounded, shallow depression with a sliver of displaced sand on
// the sun side and a lit slope on the opposite inner edge.
float oval(vec2 p,vec2 centre,vec2 radius) {
 return length((p-centre)/radius);
}
// The two middle digits lead the step and taper to rounded tips.
// A small turn at the carpus draws the outer toes around the pad.
float digit(vec2 p,vec2 center,vec2 radius,float slant){
 vec2 q=p-center;
 vec2 t=vec2(q.x+slant*q.y,q.y-slant*q.x)/radius;
 t.x*=1.-.19*clamp(t.y,-1.,1.);
 return length(t);
}
float join_pads(float a,float b){
 float k=max(.0,.31-abs(a-b));
 return min(a,b)-k*k*.8064516;
}
float palm(vec2 p){
 float pad0=oval(p,vec2(.0,.296),vec2(.431,.283));
 float front=oval(p,vec2(-.111,.126),vec2(.169,.198));
 front=min(front,oval(p,vec2(.113,.119),vec2(.171,.204)));
 pad0=join_pads(pad0,front);
 float rear=oval(p,vec2(.006,.469),vec2(.199,.196));
 rear=min(rear,oval(p,vec2(.272,.423),vec2(.205,.202)));
 rear=min(rear,oval(p,vec2(-.276,.411),vec2(.204,.196)));
 return join_pads(pad0,rear);
}
// p points rearward. The leading toe lies on the inside of each foot.
// Flex the toes apart under load, narrowing the hind impression slightly.
float track_puma(vec2 p,vec2 play,float push,float back){
 p.x*=sign(params.w)*(1.+.086*back);
 p.y*=1.+.034*back;
 p.x+=play.x*.047*(.32-p.y);
 p.y+=.033*play.y;
 float heel=palm(p);
 p.x*=1.051-.118*push;
 p.y+=.013*push;
 float dt=play.y*.036;
 float toes=digit(p,vec2(-.541,-.179+dt),vec2(.193,.241),.212);
 toes=min(toes,digit(p,vec2(-.199+dt*.39,-.461),vec2(.176,.282),.072));
 toes=min(toes,digit(p,vec2(.218,-.398-dt),vec2(.177,.264),.014));
 toes=min(toes,digit(p,vec2(.579-dt*.31,-.115),vec2(.185,.225),-.263));
 return min(heel,toes);
}
float pad(vec2 p,float kind,float mirror_axis){
 if(kind<3.5){
  // A hide sole narrows at the heel and curves around the instep.
  p.x*=-mirror_axis;
  float heel=oval(p,vec2(.051,.441),vec2(.567,.405));
  float tread=oval(p,vec2(.0,-.409),vec2(.812,.482));
  float instep=oval(p,vec2(.102,.014),vec2(.493,.49));
  return min(min(heel,tread),.23+.77*instep);
 }else{
  // Soft pad with two toes.
  p.x=abs(p.x)-.331+.149*p.y;
  float toe=oval(p,vec2(0.,-.181),vec2(.395,.703));
  float pad0=oval(p,vec2(.061,.303),vec2(.388,.583));
  return min(toe,.125+.875*pad0);
 }
}
float grain(vec2 xy){
 vec3 a=fract(vec3(xy.xyx)*vec3(.1031,.0973,.1099));
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
void fragment(){
 vec2 p=UV*2.-1.;
 float age=params.x;
 float opacity=params.y;
 float kind=params.z;
 float light=bevel.w;
 if(kind<.5){
  // The same grains remain stationary as a foot lifts. Keep the
  // lip irregular and broader in dry sand than on a wet stone.
  float push=clamp((abs(params.w)-1.)*2.5,.0,1.);
  float rock=step(.223,kind);
  float back=step(.024,mod(kind,.117));
  float loose=(1.-rock)*(1.-.39*step(.116,kind));
  vec2 play=fract(instance_offset*vec2(.613,.763))*2.-1.;
  vec4 a=texture(earth,address0*.417-.283);
  vec4 b=texture(earth,address0*1.724+.267);
  vec4 fine=texture(earth,address0*3.786-.11);
  float dust=(a.a-.5)*.649+(b.w-.5)*.756+(fine.w-.5)*.97;
  vec2 warp=(a.rg-.5)*.058+(b.rg-.5)*.026;
  vec2 point=p+warp*(.61+.48*loose);
  // The eye sees the lip before the base. The pressure estimate
  // gives a depression of about 3–7 mm in the finest sand.
  float start=track_puma(point,play,push,back);
  float soil=dust*.129*(.82+.31*loose);
  float load0=soil+.019-.097*push;
  float gap=1.-smoothstep(.44,1.08,start+load0);
  vec2 slope=eye_slope/max(1.,length(eye_slope)*.472);
  vec2 slide=slope*loose*(.038+.062*push)*gap;
  float base0=track_puma(point-slide,play,push,back);
  float cut=1.-smoothstep(.479,1.14,base0+load0);
  vec2 sample0=point-slide*(.52+.479*cut);
  float d=track_puma(sample0,play,push,back);
  float face=track_puma(sample0+side_light*.081,play,push,back);
  float df=min(.30,.342*fwidth(start));
  float contour=d+load0;
  float sink=1.-smoothstep(.46-df,1.055+df,contour);
  float wall=1.-smoothstep(.0,.309+df,abs(contour-.784));
  float rim=1.-smoothstep(.0,.231+df,abs(contour-1.03));
  // A narrow wall of sand does not occupy an entire pixel at
  // the following distance. Integrate it with the softer base.
  float see=1.-smoothstep(.041,.171,length(fwidth(p)));
  float lit=(.498+.502*see)*light*smoothstep(-.01,.167,bevel.y)*mix(.14,1.,smoothstep(.0,.015,age));
  float facing=clamp((d-face)*3.71,-1.,1.);
  float opacity0=(.971+.199*push+.104*play.x)*(1.-.214*age);
  float load=.95+.093*point.x*play.y+.071*play.x*point.y;
  float cast=smoothstep(.71,1.11,face);
  float shadow=sink*(.756+.111*push+.127*dust+.415*cast*loose*lit)*load;
  float bright=lit*loose*(rim*(.257-.299*facing)+wall*1.093*max(.0,facing));
  shadow+=wall*loose*(.174-1.127*facing*lit);
  float strength=max(.0,shadow)+max(.0,bright);
  vec3 base=vec3(.067,.045,.033)*(light*.82+.18);
  ALBEDO=mix(base,vec3(.998,.927,.798),max(.0,bright)/max(strength,.001));
  float bounds=1.-smoothstep(.927,.995,max(abs(p.x),abs(p.y)));
  ALPHA=min(.79,strength*opacity*opacity0)*bounds*(1.-smoothstep(.198,1.,age));
 }else if(kind>2.5){
  float d=pad(p,kind,params.w);
  float df=min(.25,.42*fwidth(d));
  float r=1.-smoothstep(.03,.154,length(fwidth(p)));
  float grit=(grain(floor(p*(67.)+instance_offset))-.5)*r;
  float shape=d+grit*.163;
  float depth=1.-smoothstep(.626-df,.957+df,shape);
  vec2 shift=side_light*(kind<3.5?.093:.091);
  float face=clamp((d-pad(p+shift,kind,params.w))*5.,-1.,1.);
  float edge=1.-smoothstep(.0,.221+df,abs(shape-.767));
  float ridge=1.-smoothstep(.0,.17+df,abs(shape-.983));
  // A raised lip is subdued until the foot clears it. This keeps
  // the newly planted pad from appearing to glow in its own shadow.
  float clear=mix(.21,1.,smoothstep(.0,.024,age));
  float directional=light*smoothstep(-.01,.167,bevel.y)*clear;
  float shade=depth*(.885+.212*grit)+edge*(.129-.796*face*directional);
  float lit=directional*(ridge*(.31-.3*face)+edge*.743*max(.0,face));
  lit*=1.-smoothstep(.926,1.,max(abs(p.x),abs(p.y)));
  float power=max(.0,shade)+max(.0,lit);
  vec3 low=(vec3(.102,.069,.047))*(light*.82+.18);
  ALBEDO=mix(low,vec3(.903,.812,.658),max(.0,lit)/max(power,.001));
  ALPHA=power*opacity*(1.-smoothstep(.198,1.,age));
 }else if(kind<1.5){
  float inside=1.-smoothstep(.09,.973,length(p));
  ALBEDO=vec3(.081,.057,.046)*(.14+.86*light);
  ALPHA=inside*opacity;
 }else {
  float radial=length(p);
  float d=abs(radial-.685);
  float w=sin(22.*radial+age*5.)*.5+.5;
  float alpha=.26*(1.-smoothstep(.0,.33,d))*(.46+.54*w);
  alpha+=.31*(1.-smoothstep(.012,.059,d));
  ALBEDO=mix(vec3(.44,.629,.656),vec3(.91,.956,.987),w)*(.32+.68*light);
  ALPHA=opacity*alpha*(1.-smoothstep(.1,1.,age));
 }
}
