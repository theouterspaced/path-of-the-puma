shader_type spatial;
render_mode diffuse_burley;
#include "res://materials/shared.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
uniform sampler2D poses : filter_nearest,repeat_disable;
uniform sampler2D fibers : repeat_enable,filter_linear_mipmap;
varying vec3 rest;
varying vec3 dye;
varying flat float type;
varying flat float family;
varying float shade;
varying flat float opacity;

mat4 joint(int k,int slot){
 ivec2 a=ivec2(k*3,slot);
 vec4 l=texelFetch(poses,a,0);
 vec4 m=texelFetch(poses,a+ivec2(1,0),0);
 vec4 n=texelFetch(poses,a+ivec2(2,0),0);
 return transpose(mat4(l,m,n,vec4(.0,.0,.0,1.)));
}
void vertex(){
 rest=VERTEX;
 type=round(CUSTOM0.a*255.);
 dye=CUSTOM0.rgb;
 family=round(INSTANCE_CUSTOM.y);
 opacity=INSTANCE_CUSTOM.z;
 int slot=int(round(INSTANCE_CUSTOM.x));
 int j=int(round(UV2.x));
 mat4 bone=joint(j&31,slot);
 if(UV2.y>.003){
  bone=bone*(1.-UV2.y)+joint(j>>5,slot)*UV2.y;
 }
 VERTEX=(bone*vec4(VERTEX,1.)).xyz;
 NORMAL=normalize(mat3(bone)*NORMAL);
 vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 beam=radiance(wp);
 shade=cover(wp);
}
float bump(vec2 d){
 return exp(-dot(d,d));
}
vec3 markings(vec3 p,float id,float fiber){
 vec3 golden=vec3(.759,.478,.245);
 vec3 sand=vec3(.813,.659,.446);
 vec3 warm=vec3(.59,.28,.144);
 vec3 chocolate=vec3(.282,.159,.088);
 vec3 ash=vec3(.513,.437,.341);
 vec3 night=vec3(.143,.113,.091);
 vec3 linen=vec3(.94,.864,.743);
 float x=abs(p.x);
 float y=p.y;
 float z=p.z;
 float seed=fract(id*.34919+.77);
 float row=y+fiber*.011+sin((x*1.74+z)*61.+id)*.005+sin(z*41.+p.x*33.+id)*.005;
 float col=z+fiber*.012+.011*sin(65.*p.x+49.*y+.31*id);
 float skull=smoothstep(.232,.288,z);
 float shoulder=smoothstep(.38,.46,y)*smoothstep(.223,.274,z);
 float brow=bump(vec2((x-.03)*84.,(row-.467)*121.))*smoothstep(.28,.31,z);
 float snout=smoothstep(.314,.362,col);
 float mouth=(1.-smoothstep(.402,.439,row))*snout;
 float fringe=smoothstep(.479,.53,row);
 float sock=1.-smoothstep(.052+.059*seed,.082+.071*seed,row+.027*sin(z*13.+id));
 float chin=smoothstep(.204,.223,col)*(1.-smoothstep(.37,.408,row));
 vec3 base=id==0.?golden:(id==1.?warm:(id==2.?sand:(id==3.?chocolate:(id==4.?ash:(id==5.?night:(id==6.?warm:(id==7.?golden:(id==8.?sand:ash))))))));
 float saddle=smoothstep(.261,.416,row+.044*cos((z+.116)*14.))*(1.-smoothstep(.097,.175,col));
 float belly=(1.-smoothstep(.192,.296,row))*(1.-smoothstep(.028,.068,x));
 float sooty=bump(vec2((abs(p.x)-.028)*57.,(y-.445)*57.))*smoothstep(.262,.3,z);
 float bib=bump(vec2(p.x*26.,(row-.316)*10.))*smoothstep(.174,.21,z);
 base=mix(base,night,saddle*(id==0.?.14:(id==4.||id==7.?.91:.363)));
 base=mix(base,night,(.217*fringe+.317*sooty+.633*snout*(1.-mouth))*(id==8.?0.:1.));
 if(id==3.||id==5.||id==7.){
  base=mix(base,golden,clamp(brow*.898+.664*sock+.496*snout+.514*chin+.439*belly,.0,.91));
 }
 if(id!=2.&&id!=5.){
  float pale=clamp(bib*.79+belly*.621+mouth*.69,.0,1.);
  base=mix(base,linen,pale);
 }else{
  base=mix(base,linen,.232*(bib+belly+mouth));
 }
 if(id==1.||id==4.||id==6.||id==8.||id==9.){
  float cape=smoothstep(.118,.142,col+.3*(y-.33))*(1.-smoothstep(.186,.211,col+.32*(y-.33)));
  float blaze=(1.-smoothstep(.006,.017,x+.006*sin(y*104.+id)+fiber*.012))*(1.-smoothstep(.482,.5,y))*smoothstep(.306,.323,z+.013*seed);
  float pied=max(blaze,sock);
  pied=max(pied,chin*(1.-smoothstep(.01,.06,x)));
  if(id==6.||id==4.)pied=max(pied,cape);
  if(id==9.||id==8.||id==6.){
   float patch=sin(22.*z+35.*y+id)*.49+sin(18.*x+45.*z+id)+sin(26.*y-5.*z-id);
   pied=max(pied,smoothstep(.54,.86,patch+fiber*.3)*(1.-shoulder));
  }
  base=mix(base,linen,pied*.975);
 }
 return base;
}
void fragment(){
 if(opacity<.997){
  float hash=fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));
  if(opacity<hash)discard;
 }
 vec3 al=dye;
 float rough=.877;
 float spec=.155;
 vec3 glow=vec3(0.);
 if(type<=1.||type==8.){
  vec3 p=rest;
  float grain=.0;
  if(length(VERTEX)<9.5){
   float legs=(1.-smoothstep(.144,.24,p.y))+.959*(1.-smoothstep(-.314,-.257,p.z));
   float head=smoothstep(.346,.46,p.y)*smoothstep(.208,.266,p.z);
   vec2 flank=vec2(p.x+.971*p.y-.279*p.z,p.z+.219*p.y);
   vec2 paw=vec2(p.x+p.z*.646,p.y-.487*p.z);
   vec2 face=vec2(p.x-.376*p.z+.616*p.y,p.z-.447*p.y+.361*p.x);
   float base=texture(fibers,flank*5.37).r;
   base=mix(base,texture(fibers,paw*6.61).r,clamp(legs,0.,1.));
   grain=mix(base,texture(fibers,face*8.1).r,head)-.5;
  }
  float scatter=texture(cloud,vec2((p.x+p.z)*1.176,(p.y+p.x)*1.741)).a-.5;
  float edge=1.-max(0.,dot(NORMAL,VIEW));
  al*=markings(p,family,grain+scatter*.32)*clamp(1.+grain*1.149+.111*edge*edge+scatter*.156,.413,1.64);
  al*=mix(1.,.63,rain);
  rough-=rain*.39;
 }else if(type==4.||type==5.){
  rough=.146;
  spec=.92;
  if(type==5.)glow=al*.137;
 }else if(type==6.||type==7.){
  rough=.422;
  spec=.652;
 }
 ALBEDO=al*shade;
 EMISSION=glow;
 ROUGHNESS=rough;
 SPECULAR=spec;
}
