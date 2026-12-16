shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define STONE_LIGHT
#include "res://materials/ridges.gdshaderinc"
uniform sampler2DArray surfaces:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 observer;
uniform float fringe=12.;
varying float shade;
varying float fade;
varying float strand;
#include "res://materials/tufts.gdshaderinc"
varying vec2 straws;
varying float layer;
varying float roll;
varying float fold;
void vertex() {
 vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 float d=length(observer-p);
 float amount=1.-smoothstep(fringe*.69,fringe,d);
 float seed=fract(dot(MODEL_MATRIX[3].xz,vec2(.71,.47)));
 strand=0.;
 straws=vec2(0.);
 roll=.0;
 fold=.0;
 layer=UV2.x>1.5?UV2.x:6.;
 if(UV2.x>1.5){
  // Form the poles around their axes. The lashings shrink into their
  // host beams before the groups at the edge of the view are retired.
  VERTEX.yz*=amount;
  if(UV2.x>7.5 && UV2.x<8.5){
   UV.y=(UV.y-.5)*length(MODEL_MATRIX[0].xyz)*.35+seed;
  }
 }else{
 strand=UV2.x;
 if(strand>.5){
  float bend=UV2.y*UV2.y;
  float wave=sin(.817*game_time+dot(p,vec3(.967,.614,.315)))+.618*cos(2.38*game_time+seed*3.12+2.36*p.x);
  VERTEX.x+=wave*wind_rate*bend*.0046;
  VERTEX.y+=wave*wind_rate*bend*.0053;
 }
 // Mitre the rolled corners. Instance colour alpha distinguishes
 // the terminal modules at the two ends of a span.
 if(COLOR.a<.72){
  float side=COLOR.a<.36? -1.:1.;
  float t=smoothstep(.287,.5,VERTEX.x*side);
  VERTEX.x+=side*VERTEX.z*(length(MODEL_MATRIX[2].xyz)/length(MODEL_MATRIX[0].xyz))*t;
 }
 VERTEX.z=mix(min(-.038,VERTEX.z),VERTEX.z,amount);
 VERTEX.y=mix(clamp(VERTEX.y,.061,.352),VERTEX.y,amount);
 }
 if(UV2.x<.5){
  vec3 place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
  straws=roof_coord(place,MODEL_MATRIX[2].xz);
  fold=smoothstep(.193,.513,VERTEX.y);
  vec2 axis0=normalize(MODEL_MATRIX[2].xz);
  vec3 slope=vec3(axis0.x*.793,.609,axis0.y*.793);
  NORMAL=normalize(mix(NORMAL,normalize(vec3(.0,.609*length(MODEL_MATRIX[1].xyz),.793*length(MODEL_MATRIX[2].xyz))),fold));
  roll=.536*fold*dot(slope.xz,vec2(.36,.52)) + 1.;
 }
 UV+=vec2(seed,.34*seed);
 fade=amount;
 shade=cover(p);
 beam=radiance(p);
}
void fragment(){
 if(fade<.018)discard;
 vec3 val=texture(surfaces,vec3(UV,layer)).rgb;
 if(roll>.5) {
  val=straw_course(straws,val,(.562+.417*fold)*(1.-smoothstep(5.7,14.8,length(VERTEX))));
  vec3 surface=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
  float hemi=dot(surface,normalize(vec3(.431,.89,.263)));
  float tone=(.882+.129*.609+.16*(roll-1.))*(.918+.114*hemi);
  val*=mix(1.,tone*1.067/.959,fold);
 }
 ALBEDO=val*COLOR.rgb*shade*(1.-.18*rain)*(.959-.047*strand);
 ROUGHNESS=.918;
 SPECULAR=.142;
}
