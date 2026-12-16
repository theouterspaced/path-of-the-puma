uniform sampler2D cloud : repeat_enable,filter_linear_mipmap;
uniform float cloud_shade=0.17;
uniform float wind_rate=1.0;
uniform float rain=0.0;
uniform float game_time=1.0;

#include "res://materials/overhead.gdshaderinc"
uniform vec4 projected_sky=vec4(.0,.0,.164,.0);
float cover(vec3 p){
	float fraction=projected_sky.z;
	float elevation=base_height(p.y,fraction)+thickness_of_cloud(fraction)*.257;
	vec2 q=sky_origin(p.xz,(game_time+projected_sky.w)*.000486)+projected_sky.xy*elevation;
	float dens=sky_mass(textureLod(cloud,q,3.13))-cloud_threshold(fraction);
	return 1.-cloud_shade*smoothstep(-.069,.147,dens);
}
