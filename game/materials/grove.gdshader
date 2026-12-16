shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
#include "res://materials/shared.gdshaderinc"
#define GRASS_LIGHT
#define OUTER_SLOPES
#include "res://materials/ridges.gdshaderinc"
uniform sampler2DArray petals:source_color,filter_linear_mipmap,repeat_disable;
varying float shade;
varying float layer;
uniform sampler2D near_cells : filter_nearest,repeat_disable;
void vertex(){
	vec2 v=CAMERA_POSITION_WORLD.xz-VERTEX.xz;
	vec2 r=normalize(vec2(v.y,-v.x)+vec2(.0001,.0));
	beam=radiance(VERTEX);
	shade=cover(VERTEX);
	layer=UV2.x;
	vec2 owner=(floor(VERTEX.xz/96.)+16.5)/32.;
	VERTEX.xz+=UV2.y*r;
	if(COLOR.a<.5 && textureLod(near_cells,owner,.0).r>.5)VERTEX=vec3(.0);
}
void fragment(){
	vec4 leaf=texture(petals,vec3(UV,layer));
	ALBEDO=COLOR.rgb*leaf.rgb*shade*1.094*(1.-rain*.19);
	ALPHA=leaf.a;
	ALPHA_SCISSOR_THRESHOLD=.329;
	ROUGHNESS=.94;
}
