shader_type spatial;
render_mode diffuse_lambert, specular_disabled,cull_disabled;
#include "res://materials/shared.gdshaderinc"
#define STONE_LIGHT
#include "res://materials/slant.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/valley.gdshaderinc"
#include "res://materials/upland.gdshaderinc"
#include "res://materials/projection.gdshaderinc"
#include "res://materials/furrows.gdshaderinc"
uniform sampler2D height_tex : filter_nearest,repeat_disable;
uniform sampler2D masks : filter_linear_mipmap,repeat_disable;
uniform sampler2D biome : filter_linear_mipmap,repeat_disable;
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap,repeat_enable;
varying vec3 wp;
varying vec2 land_uv;
varying float shadow;
const float SCALE=1.0/2881.0;
float y_at(vec2 p){return textureLod(height_tex,p,0.0).r;}
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	vec2 tex=wp.xz*SCALE+vec2(0.5);
	float y=y_at(tex);
	wp.y+=y;
	VERTEX.y+=y;
	NORMAL=normalize(vec3(y_at(tex-vec2(SCALE,0.0))-y_at(tex+vec2(SCALE,0.0)),2.0,
		y_at(tex-vec2(0.0,SCALE))-y_at(tex+vec2(0.0,SCALE))));
	land_uv=tex;
	shadow=cover(wp);
	beam=radiance(wp);
}
#include "res://materials/sand.gdshaderinc"
#define SLOPE_LOW
#include "res://materials/strata.gdshaderinc"
uniform float photo_zoom=1.;
void fragment(){
	line_of_sight=sunward(wp,-VERTEX.z,.121,beam);
	// This is an open height field. A grazing ray can meet the reverse
	// face of the narrow join between neighbouring levels. Light that
	// sample with its upward terrain normal, as on the adjacent patch.
	if(!FRONT_FACING)NORMAL=-NORMAL;
	vec3 world_normal=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
	vec2 p=wp.xz+wp.y*vec2(0.1,0.31);
	vec4 r=texture(masks,land_uv);
	vec4 bio=texture(biome,land_uv);
	// Only shade frequency follows magnification. Cut the channel
	// when its water and banks are resident near the observer.
	float radius=length(VERTEX);
	float dis=radius/photo_zoom;
	if(bio.g>.77 && wp.z > -527.5 && wp.z < 958.3 && radius<175.)discard;
	vec4 variations=texture(cloud,p*0.022);
	float hue=pasture(clamp((bio.b+variations.r*.55-.23)*1.21,0.,1.));
	vec3 al=mix(vec3(0.625,0.576,0.336),vec3(0.432,0.469,0.237),hue)*grass_cast();
	al=mix(al,vec3(0.45,0.396,0.335),bio.a);
	al=mix(al,vec3(.46,.32,.2),r.a);
	al=mix(al,vec3(.693,.577,.442),r.b);
	al=mix(al,vec3(.58,.51,.41),max(r.x,r.y));
	al=mix(al,vec3(.245,.364,.348),bio.g);
	vec2 uv=p*.24;
	vec2 dx=dFdx(uv),dy=dFdy(uv);
	if(dis<118.){
		// An earthen lane can cut across a sandy plaza, so evaluate its
		// edge after the sand. Preserve fractional cover on every layer.
		vec3 detail=textureGrad(surfaces,vec3(uv,18.),dx,dy).rgb;
		detail*=grass_cast()*mix(vec3(1.041,1.,.978),vec3(.796,.918,.742),hue);
		if(bio.a>.003)detail=mix(detail,textureGrad(surfaces,vec3(uv,14.),dx,dy).rgb,bio.a);
		if(r.a>.003)detail=mix(detail,textureGrad(surfaces,vec3(uv,15.),dx,dy).rgb,r.a);
		if(r.z>.003)detail=mix(detail,textureGrad(surfaces,vec3(uv,16.),dx,dy).rgb*.826,r.z);
		if(r.x>.003)detail=mix(detail,textureGrad(surfaces,vec3(uv,17.),dx,dy).rgb,r.x);
		if(r.y>.003)detail=mix(detail,textureGrad(surfaces,vec3(uv,13.),dx,dy).rgb,r.y);
		if(bio.g>.003)detail=mix(detail,textureGrad(surfaces,vec3(uv,20.),dx,dy).rgb,bio.g);
		al=mix(al,detail,.762-.762*smoothstep(47.,118.,dis));
	}
	if(r.z>.083 && dis<197.){
		float density=r.z*(1.-max(max(r.x,r.y),max(r.a,bio.g)));
		vec2 local=wp.xz;
		vec3 soil=marks(local+(variations.rg-.5)*.71);
		float wear=smoothstep(.0,1.,soil.r);
		float step0=soil.g;
		float dust=soil.b;
		float grounds=density*(1.-smoothstep(103.,197.,dis));
		float flow=grounds*(wear*.633+step0*.367);
		vec2 slope;
		al=compress_sand(al,wear,step0,dust,grounds,variations.b,rain,local,dis,slope);

	}
	if(r.a>.048){
		float extent=r.a*(1.-max(max(r.x,r.y),max(r.z,bio.g)));
		vec4 bed=plot(wp.xz,land_uv,variations.g-.5);
		al=mix(al,tilled(al,bed,dis,variations.r),extent);
		if(bed.w>-.5 && dis<66.){
			float strength=extent*(1.-smoothstep(18.,66.,dis));
			NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(bed.x,0.,bed.y)*strength*.498);
		}
	}
	vec3 rock_delta=vec3(.0);
	float exposed=wallrock(wp,world_normal,r,bio,dis);
	al=outcrops(wp,world_normal,variations,al,hue,exposed,dis,rock_delta);
	if(dis>57. && bio.g<.6)al*=mix(1.,pasture_tone(p,dis),1.-max(max(r.x,r.y),r.z));
	al*=.71+variations.r*.29+variations.g*.16+variations.a*.13;
	ALBEDO=al*silhouette(wp)*.918*bio.r*shadow*(1.0-rain*.26);
}
