shader_type spatial;
render_mode diffuse_lambert,cull_disabled,specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define STONE_LIGHT
#define OUTER_SLOPES
#include "res://materials/ridges.gdshaderinc"
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap,repeat_enable;
varying float shade;
varying float layer;
void vertex(){
	layer=UV2.x;
	shade=cover(VERTEX);
	beam=radiance(VERTEX);
}
void fragment(){
	vec3 reflectance=COLOR.rgb;
	if(layer>.5){
		reflectance*=texture(surfaces,vec3(UV,layer)).rgb;
	}
	ALBEDO=reflectance*shade*(1.-rain*.194);
}
