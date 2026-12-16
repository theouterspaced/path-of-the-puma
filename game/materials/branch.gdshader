shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
#include "res://materials/shared.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/sightline.gdshaderinc"
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap,repeat_enable;
varying vec3 wp;
varying float shade;
varying vec3 world_normal;
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	vec3 n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    shade=cover(wp)*clamp(.882+.129*n.y+.086*dot(n.xz,vec2(.36,.52)),.622,1.);
	beam=radiance(wp);
	world_normal=n;
}
void fragment(){
	float keep=visibility_at(wp,CAMERA_POSITION_WORLD,true);
	if(keep<1. && keep<fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711,.005838)))))discard;
	vec3 tc=vec3(UV,round(UV2.x));
	vec3 al=COLOR.rgb*texture(surfaces,tc).rgb;
	vec3 n=texture(relief,tc).xyz*2.-1.;
	vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);
	vec2 a=dFdx(UV),b=dFdy(UV);
	vec3 c=cross(dy,NORMAL),d=cross(NORMAL,dx);
	vec3 T=c*a.x+d*b.x;
	vec3 B=c*a.y+d*b.y;
	float power=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-18));
	NORMAL=normalize(NORMAL*max(.2,n.z)+power*(n.x*T-n.y*B));
	if(UV2.y>7.5){
		float bark=dot(al,vec3(.28,.54,.18));
		vec2 uv=vec2(wp.x+wp.z*.61,wp.y);
		vec3 flecks=texture(cloud,uv*vec2(1.29,8.7)).rgb;
		float lenticel=smoothstep(.694,.827,flecks.r);
		al=mix(al,vec3(.953,.981,.889)*(bark*1.23+.216*COLOR.g),.917);
		al+=vec3(.16,.137,.088)*lenticel;
		NORMAL=normalize(NORMAL*.42+.58*mat3(VIEW_MATRIX)*world_normal);
	}
	float hemi=dot(normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz),normalize(vec3(.431,.89,.263)));
	ALBEDO=al*shade*(.918+.114*hemi)*(1.-.20*rain);
	ROUGHNESS=.958*(1.-rain*.51);
	SPECULAR=.30;
}
