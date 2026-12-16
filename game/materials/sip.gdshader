shader_type spatial;
render_mode cull_back,diffuse_burley;
// Two swept surfaces. The first follows the curl beneath the lip.
// The second draws the column raised by contact with the water.
uniform vec4 spine[42];
uniform float light=1.;
uniform float near_fade=.57;
varying float lane;
varying vec2 mucosa;
varying float along;
void vertex() {
 int i=int(round(VERTEX.z));
 int s=i<24?0:24;
 int e=i<24?23:41;
 vec4 center=spine[i];
 vec4 a=spine[max(s,i-1)];
 vec4 b=spine[min(e,i+1)];
 vec3 axis=b.xyz-a.xyz;
 float span=length(axis);
 axis=span>.0000002?axis/span:vec3(0.,1.,0.);
 vec3 x=vec3(1.,0.,0.);
 vec3 y=cross(x,axis);
 float fraction=float(i-s)/float(e-s);
 float curl=smoothstep(.02,.86,fraction);
 float ratio=i<24?mix(.441,.314,curl):1.;
 vec2 circle=VERTEX.xy;
 vec3 off=x*circle.x+y*circle.y*ratio;
 float angle=clamp((b.w-a.w)/max(.0001,span),-2.1,2.1);
 vec3 normal=x*circle.x+y*circle.y/ratio;
 if(i<24){
  float groove=exp(-circle.x*circle.x*35.)*smoothstep(.3,.96,circle.y);
  off-=y*(groove*.057);
  normal-=x*(circle.x*groove*2.83);
 }
 NORMAL=normalize(normal-axis*angle);
 VERTEX=center.xyz+center.w*off;
 lane=i<24?0.:1.;
 mucosa=circle;
 along=fraction;
}
void fragment(){
 float d=length(VERTEX);
 if(d<near_fade){
  float grain=fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));
  if(smoothstep(near_fade*.27,near_fade,d)<grain)discard;
 }
 float edge=1.-clamp(dot(NORMAL,VIEW),.0,1.);
 if(lane<.5){
  vec3 c=mix(vec3(.319,.087,.099),vec3(.727,.373,.399),smoothstep(.01,.374,along));
  float groove=exp(-mucosa.x*mucosa.x*48.)*smoothstep(.2,.9,mucosa.y);
  c*=1.-.188*groove+.057*mucosa.y;
  float grain=fract(52.98*fract(dot(vec2(mucosa.x*483.,along*1045.),vec2(.06713,.005833))));
  ALBEDO=c*(.961+grain*.073);
  ROUGHNESS=.249+.1*grain;
  SPECULAR=.52;
 }else{
  vec3 r=reflect(-VIEW,NORMAL);
  float highlight=smoothstep(.876,.997,dot(r,normalize(vec3(.387,.79,.113))));
  float sky=smoothstep(-.31,.254,r.y);
  vec3 c=mix(vec3(.107,.236,.227),vec3(.369,.594,.68),sky);
  c=mix(c,vec3(.77,.837,.878),edge*edge);
  ALBEDO=c*.743;
  EMISSION=(c*.284+highlight*.552)*(.037+.753*light);
  ROUGHNESS=.126;
  SPECULAR=.76;
 }
}
