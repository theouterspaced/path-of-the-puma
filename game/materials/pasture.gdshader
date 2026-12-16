shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define GRASS_LIGHT
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/valley.gdshaderinc"
uniform sampler2DArray petals:source_color,filter_linear_mipmap,repeat_disable;
varying vec3 spray;
varying float range_m;
uniform sampler2D height_tex : filter_nearest,repeat_disable;
uniform sampler2D sward : filter_linear,repeat_disable;
uniform sampler2D biome : filter_linear_mipmap,repeat_disable;
uniform vec3 player_center=vec3(.0,-503.,.0);
uniform vec3 eye=vec3(.0);
uniform vec2 radii=vec2(11.6,22.);
const float K=1./2881.;
varying vec3 tint;
float height(vec2 root){
	// The terrain has an anti-diagonal from (0,1) to (1,0).
	vec2 cell=floor(root);
	vec2 t=root-cell;
	if(t.x+t.y>1.){
		cell+=vec2(1.);
		t-=vec2(1.);
	}
	vec2 base=cell*K+.5;
	vec2 step0=sign(t+.000001)*K;
	vec3 heights=vec3(textureLod(height_tex,base,.0).r,
		textureLod(height_tex,base+vec2(step0.x,.0),.0).r,
		textureLod(height_tex,base+vec2(.0,step0.y),.0).r);
	return dot(heights,vec3(1.-abs(t.x)-abs(t.y),abs(t.x),abs(t.y)));
}
void vertex(){
	vec3 foot=(MODEL_MATRIX*vec4(UV2.x,.0,UV2.y,1.)).xyz;
	vec2 loc=foot.xz*K+.5;
	float chance=textureLod(sward,loc,.0).r;
	float amount_v=UV.x;
	float radius=UV.y;
	spray=vec3(.0);
	if(UV.x>1.5){
		spray=vec3(mod(UV,vec2(2.)),floor(UV.x*.5)+47.);
		amount_v=1.-spray.y;
		radius=floor(UV.y*.5);
	}
	float range0=radius<.5?radii.x:radii.y;
	float amount=smoothstep(COLOR.a-.019,COLOR.a+.196,chance);
	float show=amount*(1.-smoothstep(range0*.593,range0,length(foot.xz-eye.xz)));
	tint=vec3(.0);
	beam=1.;
	range_m=.0;
	if(show<.028){
		VERTEX=vec3(.0);
	} else {
		foot.y=height(foot.xz);
		beam=radiance(foot);
		vec4 site=textureLod(biome,loc,.0);
		vec4 detail=textureLod(cloud,foot.xz*.071,.0);
		float water=pasture(clamp((site.b+detail.r*.55-.23)*1.21,.0,1.));
		float dis=length(foot-eye);
		range_m=dis;
		show*=1.-smoothstep(range0*.7,range0,dis);
		vec3 young=vec3(.897,.982,.979);
		vec3 straw=vec3(1.152,1.049,1.065);
		float tone=1.054*site.r*(.85+.314*detail.g);
		tint=mix(straw,young,water)*grass_cast()*tone*cover(foot);
		float factor=(.813+.361*chance)*mix(.86,1.136,water);
		float sway=amount_v*max(.0,VERTEX.y);
		float push=sin(dot(foot.xz,vec2(.716,.453))+game_time*1.467)+.41*sin(foot.z*2.15+game_time*2.482)+.3*cos(foot.x*3.81+game_time*1.98);
		vec3 wind=vec3(.124,-.026,.051)*(push*wind_rate*sway);
		vec2 delta=foot.xz-player_center.xz;
		float pressure=1.-smoothstep(.039,.565,length(delta));
		pressure*=1.-smoothstep(.17,.65,abs(foot.y-player_center.y));
		wind.xz+=normalize(delta+.001)*pressure*sway*.962;
		wind.y-=pressure*sway*.756;
		VERTEX.xz=UV2+(VERTEX.xz-UV2)*(.47+.53*show);
		if(spray.z>1. && spray.y>.5){
			foot.y=height((MODEL_MATRIX*vec4(VERTEX,1.)).xz);
		}
		VERTEX.y=foot.y+VERTEX.y*factor*show-.009*(1.-show);
		VERTEX+=(wind*show)*mat3(MODEL_MATRIX);
	}
}
void fragment(){
	vec3 c=COLOR.rgb;
	float opacity=1.;
	if(spray.z>1.){
		vec4 blade=texture(petals,spray,-.577);
		c*=blade.rgb;
		c*=1.016-.071*smoothstep(.315,.94,spray.y);
		// The bases of the clustered stalks read together at a distance.
		float foot=smoothstep(.273,.965,spray.y);
		vec3 dry=vec3(.493,.467,.249);
		vec3 green=vec3(.368,.399,.194);
		vec3 straw=mix(green,dry,season==1.?.95:(season==3.?.03:.468));
		c=mix(clamp(c,vec3(.0),vec3(.778)),straw,foot*.371);
		opacity=blade.a+.026;
	}
	ALBEDO=c*tint*(1.-rain*.207);
	ALPHA=opacity;
	ALPHA_SCISSOR_THRESHOLD=.536-.155*smoothstep(3.1,15.8,range_m);
	// Share the sky light between the two faces of each blade.
	vec3 sky=VIEW_MATRIX[1].xyz;
	if(dot(NORMAL,sky)<.0)NORMAL=-NORMAL;
	NORMAL=normalize(NORMAL+.316*sky);
	ROUGHNESS=.484;
}
