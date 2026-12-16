shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define GRASS_LIGHT
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/sightline.gdshaderinc"
uniform sampler2DArray petals:source_color,filter_linear_mipmap,repeat_disable;
uniform float season=0.;
uniform vec4 worked_row=vec4(0.);
varying vec3 point;
varying vec3 tint;
varying vec3 layer;
void vertex(){
	vec3 root=MODEL_MATRIX[3].xyz;
	vec2 delta=crop_eye.xz-root.xz;
	vec2 side=vec2(delta.y,-delta.x);
	side*=inversesqrt(dot(side,side)+.00002);
	vec2 right=vec2(dot(side,normalize(MODEL_MATRIX[0].xz)),dot(side,normalize(MODEL_MATRIX[2].xz)));
	float kind=round(UV2.x)-9.;
	float breadth=kind<.5?.817:(kind<1.5?.461:.799);
	float h=1.;
	float density=kind<.5?.206:(kind<1.5?.227:.638);
	float luma=kind<.5?1.067:(kind<1.5?.899:.909);
	if(season>.5 && season<1.5){
		h=kind<.5?.219:(kind<1.5?.202:.27);
		vec2 plot=root.xz-worked_row.xy;
		vec2 normal=worked_row.zw;
		if(dot(normal,normal)>.5 && abs(dot(plot,normal))<.69
			&& abs(dot(plot,vec2(normal.y,-normal.x)))<6.27)VERTEX=vec3(.0);
		density=.126;
		luma=.989;
	} else if(season>1.5 && season<2.5){
		h=kind<.5?.31:(kind<1.5?.264:.27);
		breadth=kind<.5?.448:(kind<1.5?.326:.515);
		density=kind<.5?1.061:(kind<1.5?2.04:.405);
		luma=kind<.5?.958:(kind<1.5?.871:.924);
	} else if(season>2.5){
		h=kind<.5?.83:(kind<1.5?.782:.682);
		breadth=kind<.5?.737:(kind<1.5?.474:.599);
		luma=kind<.5?1.007:(kind<1.5?.799:.875);
	}
	// The alpha channel stores the maximum draw distance divided by 100.
	// The step varies with the exact root position, so that neighboring
	// plants never disappear in a straight line across a field.
	float d=length(delta);
	float depth=100.*COLOR.a;
	float threshold=depth-4.*fract(dot(root.xz,vec2(.772,.443)));
	float reach=1.-smoothstep(threshold*.765,threshold,d);
	if(show_runner)reach*=smoothstep(.142,.514,d);
	float width=length(vec2(right.x,right.y*breadth*.92));
	VERTEX.xz=right*VERTEX.x*max(.28,width);
	VERTEX.y=(VERTEX.y+.103)*h-.103;
	VERTEX*=reach;
	point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float sway=sin(dot(root.xz,vec2(.716,.453))+game_time*1.467)*wind_rate;
	vec3 wind=vec3(.075,.004,.033)*sway;
	vec2 gap=root.xz-player_center.xz;
	if(dot(gap,gap)<1. && abs(root.y-player_center.y)<2.12){
		float push=1.-smoothstep(.0,.96,length(gap));
		wind.xz+=normalize(gap+.0001)*push*.801;
		wind.y-=push*.61;
	}
	wind*=h*UV2.y*reach;
	// Open a narrow sight line by bending the tips away from the cat.
	// Leave the roots fixed in their furrow and clear them gradually as
	// the lens passes. Close studies in photo mode keep the upright stalk.
	if(show_runner && d<11.){
		vec3 aim=player_center+vec3(.0,.52,.0)-crop_eye;
		float t=clamp(dot(-delta,aim.xz)/max(.001,dot(aim.xz,aim.xz)),.0,1.);
		vec3 spine=crop_eye+t*aim;
		vec2 offset=root.xz-spine.xz;
		float gap_h=spine.y-root.y;
		float push=(1.-smoothstep(.073,.966,length(offset)))
			*smoothstep(-.58,.43,gap_h)*(1.-smoothstep(2.15,3.46,gap_h));
		float high=max(.0,point.y-root.y);
		vec2 side_push=offset*inversesqrt(dot(offset,offset)+.047);
		wind.xz+=side_push*(.66*push*high);
		wind.y-=push*high*.705;
	}
	VERTEX+=wind*mat3(MODEL_MATRIX)/max(.16,dot(MODEL_MATRIX[0].xyz,MODEL_MATRIX[0].xyz));
	point+=wind;
	beam=radiance(root);
	float mature=1.-smoothstep(36.,115.,d);
	tint=COLOR.rgb*cover(root)*(1.-rain*.19)*mix(.934,luma,mature)*1.079;
	float alpha=.475-.265*smoothstep(8.,58.,d);
	layer=vec3(36.+season*3.+kind,alpha/(1.+density*mature),d);
}
void fragment(){
	if(layer.z<12.){
		float keep=visibility_at(point,CAMERA_POSITION_WORLD,false);
		if(keep<1. && keep<fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711,.005838)))))discard;
	}
	vec4 leaf=texture(petals,vec3(UV,layer.x));
	vec3 paint=leaf.rgb*tint;
	ALBEDO=mix(paint,vec3(dot(paint,vec3(.33,.54,.13))),.15);
	NORMAL=VIEW_MATRIX[1].xyz;
	ROUGHNESS=.94;
	ALPHA=leaf.a;
	ALPHA_SCISSOR_THRESHOLD=layer.y;
}
