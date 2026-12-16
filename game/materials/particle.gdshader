shader_type spatial;
render_mode unshaded,cull_disabled,shadows_disabled,depth_draw_never;
#include "res://materials/shared.gdshaderinc"
uniform float light=1.;
varying vec4 params;
void vertex() {
 params=INSTANCE_CUSTOM;
 // Use the instance basis for width and height, then turn toward the eye.
 vec3 p=(VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.)).xyz;
 vec2 size=vec2(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz));
 vec2 a=VERTEX.xy*size;
 if(params.z>.5 && params.z<1.5){
  // A fraction of a frame of travel, projected on the image plane.
  vec2 v=(mat3(VIEW_MATRIX)*MODEL_MATRIX[1].xyz).xy;
  vec2 axis=length(v)>.0001?normalize(v):vec2(.0,1.);
  a=axis*VERTEX.y*(size.x+length(v))+vec2(axis.y,-axis.x)*VERTEX.x*size.x;
 }
 if(abs(params.z-4.)<.25){
  vec3 vertical=mat3(VIEW_MATRIX)*vec3(0.,1.,0.);
  // Steady the base against the hearth even for a steep player camera.
  vec3 stem=normalize(mix(vertical,vec3(.0,1.,.0),.386*smoothstep(.58,.99,abs(vertical.z))));
  p+=stem*a.y;
  p.x+=a.x;
 }else p.xy+=a;

 POSITION=PROJECTION_MATRIX*vec4(p,1.);
}
void fragment() {
 vec2 p=UV*2.-1.;
 float age=params.x;
 float mode=params.z;
 float seed=params.w;
 float dist=dot(p,p);
 if(dist>.997)discard;
 float radial=1.-smoothstep(.02,1.,dist);
 vec3 color=vec3(.763,.617,.452);
 float alpha=radial*.13;
 if(mode<.5){
  float grain=texture(cloud,UV*.43+vec2(seed,age*.174)).g;
  alpha*=smoothstep(.17,.77,grain)*smoothstep(.0,.12,age)*(1.-smoothstep(.153,1.,age));
  color*=.29+.71*light;
 }else if(mode<1.5){
  float glint=1.-smoothstep(.03,.413,length(p-vec2(.16,-.386)));
  float rim=smoothstep(.23,.721,dist);
  float shine=clamp(glint+(.18+.47*rim+smoothstep(.137,.75,p.y)*.46),.0,1.);
  color=mix(vec3(.16,.243,.271),vec3(1.,1.,.982),shine)*(.241+.77*light);
  alpha=(.36+.34*shine+.28*glint)*(1.-smoothstep(.57,1.,dist))*(1.-age*age);
 }else if(mode<2.5){
  color=vec3(1.,.651,.263);
  alpha=radial*.76*sin(PI*age);
 }else if(mode<3.5){
  float grain=texture(cloud,UV*.34+vec2(seed,-age*.24)).r;
  alpha=radial*.152*smoothstep(.097,.815,grain)*smoothstep(.0,.16,age)*(1.-smoothstep(.3,1.,age));
  color=mix(vec3(.233,.262,.312),vec3(.823,.795,.736),light);
 }else if(mode>4.5){
  vec2 c=UV*vec2(.194,.366)+vec2(seed,seed*.61+age*.412);
  float slow=texture(cloud,c).g;
  float ripple=texture(cloud,c*vec2(2.16,1.8)+vec2(.173+age*.096,0.)).r;
  float curl=smoothstep(.286,.723,slow*.556+ripple*.444);
  color=mix(vec3(.596,.531,.46),vec3(.975,.958,.922),light);
  alpha=radial*(.079+.216*curl)*smoothstep(.017,.17,age)*(1.-smoothstep(.214,.995,age));
 }else{
  vec2 uv=UV-vec2(.5,1.);
  float f=game_time+seed*37.;
  float climb=-uv.y;
  vec2 xy=vec2(uv.x*.428+seed,uv.y*.223+f*.497);
  vec2 warp=texture(cloud,xy*.72).rg-.5;
  float side=uv.x+climb*(.062*sin(f*8.3+climb*5.9)+.536*warp.x);
  float small=texture(cloud,xy*vec2(2.09,1.35)+warp*.16).g-.5;
  float core=1.-climb-abs(side)*2.29+warp.y*.753+.911*small;
  float lum=smoothstep(.174,.805,core-.129*climb);
  color=mix(vec3(1.,.104,.006),vec3(1.,.632,.084),smoothstep(.086,.606,core));
  color=mix(color,vec3(1.,.922,.361),lum*.741);
  float edge=smoothstep(.011,.194,climb)*(1.-smoothstep(.684,1.,climb));
  alpha=(smoothstep(.063,.282,core)+.147*radial)*edge*sqrt(radial);
 }
 ALBEDO=color;
 ALPHA=alpha*params.y;
}
