#include "res://materials/shared.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/projection.gdshaderinc"
uniform vec3 sky_sun=vec3(.0,.7,.0);
uniform vec3 sky_tint : source_color = vec3(.47,.69,.79);
uniform vec3 sky_horizon : source_color = vec3(.77,.78,.75);
uniform vec3 sky_high : source_color = vec3(.15,.41,.66);
uniform vec3 sun_tint : source_color=vec3(1.);
uniform vec3 sun=vec3(0.4,0.6,0.5);
uniform float daylight=1.;
uniform float optics=1.;
uniform vec4 paws[12];
uniform int splash_count=0;
uniform vec4 chest=vec4(.0);
uniform vec3 stroke=vec3(.0);
varying vec3 wp;
varying float rapids;
#ifdef TRANSMISSION
uniform sampler2D scene_depth:hint_depth_texture,filter_nearest,repeat_disable;
uniform sampler2D scene_color:hint_screen_texture,filter_linear,repeat_disable;

float depth_at(vec2 uv,mat4 inverse_p){
 float z=textureLod(scene_depth,uv,0.).x*2.-1.;
 return -(inverse_p[2].z*z+inverse_p[3].z)/(inverse_p[2].w*z+inverse_p[3].w);
}
// Intersect a reflected ray with the visible terrain. A failed crossing,
// the end of the screen and very distant hits fade into the sky estimate.
vec4 reflected(vec3 start,vec3 direction,mat4 projection,mat4 inverse_p){
 float last_t=.0;
 float span=.106+clamp(-start.z*.009,.0,.37);
 float t=span;
 vec4 result=vec4(.0);
 float prev=.0;
 int steps=optics>1.5?18:13;
 for(int i=0;i<18;i++){
  if(i>=steps)break;
  vec3 probe=start+direction*t;
  vec4 q=projection*vec4(probe,1.);
  if(q.w<.091)break;
  vec2 uv=q.xy/q.w*.5+.5;
  if(any(greaterThan(abs(uv-.5),vec2(.499))))break;
  float gap=depth_at(uv,inverse_p)+probe.z;
  if(gap<.0 && prev>=.0){
   float left=last_t;
   float right=t;
   for(int k=0;k<3;k++){
    float middle=(left+right)*.5;
    vec3 src=start+direction*middle;
    vec4 p=projection*vec4(src,1.);
    vec2 pixel=p.xy/p.w*.5+.5;
    float dist=depth_at(pixel,inverse_p)+src.z;
    if(dist<.0){
     right=middle;
     gap=dist;
     uv=pixel;
    }else left=middle;
   }
   vec2 edge=abs(uv-.5);
   float safe=1.-smoothstep(.392,.503,max(edge.x,edge.y));
   float confidence=safe*(1.-smoothstep(.06+span*.23,.29+span*1.06,-gap));
   result=vec4(textureLod(scene_color,uv,0.).rgb,confidence*(1.-smoothstep(13.,36.,t)));
   break;
  }
  prev=gap;
  last_t=t;
  span*=optics>1.5?1.229:1.366;
  t+=span;
 }
 return result;
}
#endif
// The front and back edges of gaps in the free fall. Coordinates along
// the tube are proportional to time since water left the lip.
uniform int division_count=0;
uniform vec4 division[14];
varying vec2 interruption;
vec2 divide_stream(vec3 world,vec2 tube) {
 for(int i=0;i<2;i++){
  if(i>=division_count)break;
  int offset=i*7;
  vec4 area=division[offset];
  vec3 delta=world-area.xyz;
  if(dot(delta,delta)>area.w)continue;
  int edge=int(round(tube.x*9.))%9;
  vec4 pair=division[offset+2+edge/2];
  return (edge%2==0)?pair.xy:pair.zw;
 }
 return vec2(1.002);
}
float reaching_basin(vec3 world) {
 float volume=1.;
 for(int i=0;i<2;i++){
  if(i>=division_count)break;
  vec4 outfall=division[i*7+1];
  vec3 r=world-outfall.xyz;
  volume-=outfall.w*(1.-smoothstep(.29,1.14,dot(r,r)));
 }
 return max(.0,volume);
}
void vertex(){
 if(UV2.x>.5 && UV2.x<1.5){
  float angle=UV.y*28.28-game_time*27.31;
  VERTEX+=NORMAL*(.0027*sin(angle)+.0031*cos(angle*1.62+UV.x*18.85))*smoothstep(.0,.41,UV.y);
 }
 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 interruption=vec2(1.002);
 if(division_count>0 && UV2.x>.5 && UV2.x<1.5)interruption=divide_stream(wp,UV);
 rapids=smoothstep(.004,.044,1.-abs(NORMAL.y));
	beam=radiance(wp);
 VERTEX.y+=(UV2.x<.5?.012:.002)*sin(wp.x*3.96+wp.z*3.-game_time*4.);
}
#include "res://materials/air.gdshaderinc"
vec3 sky_image(vec3 r,float mu){
 float h=max(.0,r.y);
 float amount=projected_sky.z;
 vec3 c=air_colour(r,sky_sun,amount,sky_horizon,sky_tint,sky_high);
 float edge=cloud_threshold(amount);
 vec2 ray=slope_of_ray(r);
 vec2 uv=sky_origin(wp.xz,(game_time+projected_sky.w)*.000486)+base_height(wp.y,amount)*ray;
 vec2 drift=thickness_of_cloud(amount)*ray;
 vec4 l=texture(cloud,uv+drift*.247);
 vec4 m=texture(cloud,uv+drift*.493);
 float cover0=max(sky_mass(l),sky_mass(m)-.055)-edge;
 float w=smoothstep(-.061,.136,cover0)*smoothstep(.043,.206,h);
 c=mix(c,sky_horizon*(.849+.25*l.g)+daylight*sun_tint*.131*pow(mu,8.),w*.925);
 float hill=smoothstep(.025,.199,r.y);
 c*=mix(vec3(.349,.373,.339),vec3(1.),hill);
 return c+sun_tint*(.12*pow(mu,6.)+.24*pow(mu,48.))*daylight;
}

void fragment(){
 vec2 pos=wp.xz;
 float mode=UV2.x;
 bool run=mode<.5 && length(UV-pos)>.082;
 bool spout=mode>.5 && mode<1.5;
 if(spout && UV.y>interruption.x && UV.y<interruption.y)discard;
 bool still_basin=mode<.5 && !run;
 float eye=length(VERTEX);
 // Clear drops that pass right across the near plane. Keep the
 // shoulder in sight when the orbit goes through a fountain.
 if(spout && eye<.442){
  float pattern=fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));
  if(smoothstep(.174,.442,eye)<pattern)discard;
 }
 float near0=1.-smoothstep(35.,96.,eye);
 float side=min(UV2.y,1.-UV2.y);
 float bank=run?(1.-smoothstep(.041,.186,side)):.0;
 float speed=run?.82+rapids*.434:.097;
 vec2 p=run?UV:pos;
 vec2 shift=vec2(.0,speed*game_time);
 vec4 x=texture(cloud,(p-shift)*vec2(.146,.106)+vec2(.013,-.008)*game_time);
 vec4 y=texture(cloud,(p.yx-shift.yx*.72)*vec2(.082,.178)-.014*game_time);
 vec4 s=texture(cloud,(p-shift*.91)*vec2(.649,.381)+x.ag*.047-vec2(.029,.044)*game_time);
 vec4 t=texture(cloud,(p.yx-shift.yx*1.12)*vec2(.82,1.066)+vec2(.033,-.062)*game_time);
 vec2 large=x.xz+y.ga-1.;
 vec2 small=s.zy-t.xy;
 float angle=dot(pos,vec2(22.31,13.751))-game_time*6.714+x.a*13.411;
 float angle1=dot(pos,vec2(14.761,-8.338))+game_time*3.91+x.r*16.41;
 vec2 ridges=vec2(.819,.572)*cos(angle)+vec2(.927,-.376)*sin(angle1);
 float choppy=run?.932+bank*.26+rapids*.327:still_basin?.634:.333;
 vec2 normal0=(.174*large+.224*small+.019*ridges*near0)*choppy;
 normal0*=1.+.52*rain;
 float crest=dot(s.rg,vec2(.55,.45));
 float foam=.0;
 float cscale=1.;
 float liquid=.0;
 if(run){
  float white=x.x+x.y*.38+y.g*.58;
  foam=.477*smoothstep(1.467,1.744,white+bank*.197);
  foam+=.53*bank*smoothstep(.596,.878,crest+small.x*.317);
  foam+=rapids*smoothstep(.543,.799,t.z+small.x*.4)*.614;
 }else if(spout){
  float f=UV.y-1.78*game_time;
  vec2 tube=vec2(UV.x*1.113,f*.224);
  vec4 ribs=texture(cloud,tube);
  float glint=sin(6.28318*UV.x*7.+ribs.x*6.91+.38*sin(f*31.));
  liquid=smoothstep(.677,.978,glint);
  normal0+=(ribs.xz-.5)*.297;
  foam=.127+.341*liquid+.218*smoothstep(.219,.75,ribs.x);
  foam+=.158*smoothstep(.153,.93,UV.y)*smoothstep(.391,.546,ribs.r);
 }else if(mode>1.5 && mode<2.5){
  float radius=length(UV);
  float arriving=division_count>0?reaching_basin(wp):1.;
  float angle0=radius*57.-game_time*14.61+s.x*.566;
  float amount=1.-smoothstep(.034,1.346,radius);
  // The surface has its own arbitrary orientation in the court.
  vec2 du=dFdx(UV);
  vec2 dv=dFdy(UV);
  float orient=sign(du.x*dv.y-du.y*dv.x);
  vec2 u=normalize(orient*(dFdx(pos)*dv.y-dFdy(pos)*du.y));
  vec2 v=normalize(orient*(dFdy(pos)*du.x-dFdx(pos)*dv.x));
  vec2 dir=(u*UV.x+v*UV.y)/max(.005,radius);
  normal0+=dir*amount*sin(angle0)*.174*arriving;
  foam+=amount*smoothstep(.631,.978,cos(angle0))*.179;
  foam+=smoothstep(.0,.174,.237-radius+.235*(t.y-.5))*.832;
  foam+=.5*amount*smoothstep(.616,.772,t.y);
  foam*=arriving;
 }else if(mode>2.5)foam=.13*crest;
 if(!spout && (splash_count>0 || chest.w>.0) && dot(wp-chest.xyz,wp-chest.xyz)<113.){
  vec2 turn=vec2(.0);
  for(int i=0;i<12;i++){
   if(i>=splash_count)break;
   vec4 spot=paws[i];
   vec2 off=pos-spot.xy;
   float age=spot.z;
   float d=length(off);
   if(spot.w<.0){
    // The touch of a tongue makes a much narrower pair of rings.
    float wave=d-(.011+.436*age-.117*age*age);
    float relief=(1.-smoothstep(.006,.063+.019*age,abs(wave)))*(1.-age)*(-spot.w);
    turn+=off/max(.006,d)*relief*.269*sin(wave*173.);
    foam+=relief*.132*(1.-smoothstep(.0,.026,d))*(1.-smoothstep(.03,.37,age));
    continue;
   }
   float phase=d-(.063+.986*age-.157*age*age);
   float pulse=(1.-smoothstep(.0,.109+.11*age,abs(phase)))*(1.-age)*spot.w;
   turn+=off/max(.042,d)*(pulse*.203)*sin(phase*55.);
   foam+=pulse*(.04+.137*(1.-smoothstep(.0,.035,abs(phase)))+.45*(1.-smoothstep(.0,.26,age)));
  }
  if(chest.w>.0){
   vec2 relative=pos-chest.xz;
   float across=abs(dot(relative,stroke.yx*vec2(1.,-1.)));
   float along=dot(relative,stroke.xy);
   float side0=max(.0,abs(along)-.379);
   float d=length(vec2(across,side0));
   float swell=chest.w*(1.-smoothstep(.15,.609,d));
   float peak=(d-.17)*34.-game_time*9.93;
   turn+=relative/max(.119,length(relative))*swell*.111*sin(peak);
   float wake=(across-.206-.33*max(-along,.0));
   float waves=sin(wake*27.47-.828);
   float reach=(1.-smoothstep(.0,.426,abs(wake)))*(1.-smoothstep(.29,1.58,-along));
   reach*=stroke.z*chest.w*(1.-smoothstep(.29,.672,along));
   turn+=stroke.yx*vec2(1.,-1.)*reach*.15*waves*sign(dot(relative,stroke.yx*vec2(1.,-1.)));
   foam+=(.167*swell+.289*reach)*smoothstep(.48,.73,s.r);
   cscale*=1.-.481*swell;
  }
  normal0+=turn;
 }
 if(rain>.016 && !spout){
  vec2 uv=wp.xz*2.919;
  vec2 cell=floor(uv);
  vec2 q=fract(uv)-.5;
  float rnd=fract(73.459*fract(dot(cell,vec2(.04617,.74167))));
  q+=vec2(rnd-.5,fract(rnd*8.)-.5)*.373;
  float timing=fract(game_time*2.437+rnd*15.6);
  float rings=sin((length(q)-timing*.392)*75.)*(1.-timing);
  rings*=1.-smoothstep(.0,.157,abs(length(q)-timing*.369));
  normal0+=rings*rain*q*1.17;
 }
 vec3 n=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(normal0.x,0.,normal0.y));
 vec3 ray=reflect(-VIEW,n);
 vec3 r=mat3(INV_VIEW_MATRIX)*ray;
 float mu=clamp(dot(r,sun),.0,1.);
 float facing=clamp(dot(VIEW,n),.0,1.);
 float fresnel=pow(1.-facing,3.9);
 float shine=spout?.274+.291*fresnel:.174+.641*fresnel;
 vec3 reflected_sky=sky_image(r,mu);
 vec3 c=mix(vec3(.095,.205,.178),vec3(.211,.322,.236),x.a);
 if(run)c=mix(c,vec3(.286,.271,.184),.251);
 if(spout)c=mix(c,vec3(.371,.463,.513),.758);
 vec3 reflection=reflected_sky;
 float path=spout?.109:.602;
 vec3 submerged=vec3(.0);
 float used=.0;
 #ifdef TRANSMISSION
 if(eye<96.){
  float thickness=max(.0,depth_at(SCREEN_UV,INV_PROJECTION_MATRIX)+VERTEX.z);
  float turn=spout?.17:.079;
  vec2 offset=(n.xy-NORMAL.xy)*(turn*smoothstep(.01,.517,thickness))*(3./(eye+1.3));
  vec2 uv=clamp(SCREEN_UV+offset,vec2(.0),vec2(1.));
  float refracted=depth_at(uv,INV_PROJECTION_MATRIX)+VERTEX.z;
  float valid=smoothstep(.0,.139,refracted);
  vec2 image=mix(SCREEN_UV,uv,valid);
  thickness=mix(thickness,refracted,valid);
  path=spout?.103:thickness/max(VIEW.z,.23);
  used=near0*(spout?.431:.851*exp(-path*1.079));
  submerged=textureLod(scene_color,image,0.).rgb*vec3(.842,.982,.962);
  if(!spout && eye<46. && facing<.956){
   vec4 look=reflected(VERTEX+NORMAL*.039,ray,PROJECTION_MATRIX,INV_PROJECTION_MATRIX);
   reflection=mix(reflection,look.rgb,look.a*(1.-smoothstep(29.,46.,eye)));
  }
 }
 #endif
 float sparkle=1.-abs(sin(16.1*small.x+4.*x.r+angle1*.53));
 float glint=pow(mu,339.)*(.174+.70*sparkle);
 glint+=pow(mu,2204.)*1.21;
 c*=silhouette(wp)*cscale*cover(wp);
 float spread=clamp(foam,.0,.953);
 float light=(1.-spread)*shine;
 ALBEDO=c*((1.-used)*(1.-spread)*(1.-shine))+spread*vec3(.811,.861,.85);
 NORMAL=n;
 ROUGHNESS=.356+rain*.063;
 SPECULAR=.092;
 EMISSION=reflection*light+submerged*(used*(1.-shine)*(1.-spread));
 EMISSION+=liquid*.132*sky_horizon+sun_tint*beam*glint*(1.-rain*.971)*(.187+.813*daylight);
}
