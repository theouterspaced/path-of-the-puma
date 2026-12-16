shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define STONE_LIGHT
#include "res://materials/slant.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/blocks.gdshaderinc"
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap,repeat_enable;
varying vec3 tint;
varying vec3 rock_point;
varying vec2 treatment;
uniform sampler2D near_cells : filter_nearest,repeat_disable;
void vertex(){
	vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	vec3 n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	float cast=clamp(.882+.129*n.y+.086*dot(n.xz,vec2(.36,.52)),.62,1.);
	rock_point=wp/5.9;
	if(abs(UV2.x-14.)<.45 && UV2.y>.981)cast=1.;
	tint=COLOR.rgb*cover(wp)*cast;
	treatment=UV2;
	beam=radiance(wp);
	if(treatment.x<-.5 && textureLod(near_cells,UV,.0).r>.5)VERTEX=vec3(.0);
}
void fragment(){
	line_of_sight=sunward(rock_point*5.9,-VERTEX.z,.51,beam);
	vec3 c=tint;
	if(abs(treatment.x-14.)<.45 && treatment.y>.981){
		// The same limestone and stains as the close surface, projected
		// along the three axes. Leave the fine relief to the near mesh.
		vec3 n=mat3(INV_VIEW_MATRIX)*NORMAL;
		vec3 weights=n*n;
		weights*=weights;
		weights/=dot(weights,vec3(1.))+.00001;
		vec3 q=rock_point;
		q.y+=.021*sin(q.z*2.137+q.x*3.94);
		vec3 stone=texture(surfaces,vec3(q.zy,14.)).rgb*weights.x;
		stone+=texture(surfaces,vec3(q.xz,14.)).rgb*weights.y;
		stone+=texture(surfaces,vec3(q.xy,14.)).rgb*weights.z;
		vec3 variation=texture(cloud,(q.xz+q.y)*.184).xyz;
		float stain=smoothstep(.43,.697,variation.r*.72+variation.g*.34);
		c*=stone*mix(vec3(.964,.991,1.),vec3(.708,.701,.67),stain)*1.128;
	} else if(treatment.x>.5 && (treatment.x<21. || treatment.x>23.5)){
		if(treatment.x<2.5 || treatment.x>23.5){
			vec3 panel=stone_panel(UV,floor(treatment.x+.5));
			vec2 gx=dFdx(UV)*vec2(.9375,1.);
			vec2 gy=dFdy(UV)*vec2(.9375,1.);
			c*=textureGrad(surfaces,panel,gx,gy).rgb;
		} else {
			c*=texture(surfaces,vec3(UV,treatment.x)).rgb;
		}
	}
	if(treatment.y>1.75 && treatment.x<5.51){
		c*=.56+.49*smoothstep(2.,3.51,treatment.y);
	}
	ALBEDO=c*(1.-rain*.18);
}
