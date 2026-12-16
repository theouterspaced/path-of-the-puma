shader_type spatial;
render_mode diffuse_burley,cull_disabled;
#include "res://materials/shared.gdshaderinc"
#include "res://materials/slant.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/valley.gdshaderinc"
#include "res://materials/upland.gdshaderinc"
#include "res://materials/furrows.gdshaderinc"
uniform sampler2D height_tex : filter_nearest,repeat_disable;
uniform sampler2D masks : filter_linear_mipmap,repeat_disable;
uniform sampler2D biome : filter_linear_mipmap,repeat_disable;
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap,repeat_enable;
uniform float quality=1.0;
uniform sampler2D sward:filter_linear,repeat_disable;
uniform sampler2DArray strawbed:filter_linear_mipmap,repeat_disable;
float blades(vec2 p,vec2 coords,float dis){
	float reach=quality<.5?6.5:(quality<1.5?11.6:16.8);
	if(dis>reach*1.16)return 1.;
	float density=textureLod(sward,coords,.0).r;
	if(density<.035)return 1.;
	ivec2 cell=ivec2(floor(p*.125))+ivec2(168);
	int seed=(271*cell.x+643*cell.y+13*cell.x*cell.y)%2081;
	int turn=(seed/4)%4;
	vec2 c=fract(p*.125)-.5;
	if(turn==1)c=vec2(-c.y,c.x);
	if(turn==2)c=-c;
	if(turn==3)c=vec2(c.y,-c.x);
	vec4 tuft=textureLod(strawbed,vec3(c+.5,float(seed%4)),max(.0,log2(.14*dis+.001)));
	vec4 weight=clamp(3.93*density-vec4(.217,1.273,2.254,3.241),.0,1.);
	float shade=dot(tuft,weight);
	float amount=1.-smoothstep(reach*.57,reach*1.126,dis);
	return 1.-amount*(.079*density+.54*(1.-exp(-1.44*shade)));
}
varying vec3 wp;
varying vec2 land_uv;
varying float shadow;
const float SCALE=1.0/2881.0;
float y_at(vec2 p){
	return textureLod(height_tex,p,0.0).r;
}
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	vec2 tex=wp.xz*SCALE+vec2(0.5);
	// The fill between a retaining wall and the metre grid is already
	// set to its final height. Project the same soil, wear, shadows and
	// vegetation over both meshes up to their exact line of contact.
	if(UV2.x<.5){
		float y=y_at(tex);
		wp.y+=y;
		VERTEX.y+=y;
	}
	vec3 terrain=normalize(vec3(y_at(tex-vec2(SCALE,0.0))-y_at(tex+vec2(SCALE,0.0)),2.0,
		y_at(tex-vec2(0.0,SCALE))-y_at(tex+vec2(0.0,SCALE))));
	// At the retaining wall, resolve the narrow strip of level earth
	// separately from the steep hillside immediately below the stones.
	float retained=UV2.x>14.5 ? UV2.y : 0.;
	NORMAL=normalize(mix(terrain,NORMAL,retained*.918));
	land_uv=tex;
	shadow=cover(wp);
	beam=radiance(wp);
}
vec3 dryland(vec2 p, float hue){
	vec3 a=texture(surfaces,vec3(p*0.28,18.)).rgb;
	vec3 b=texture(surfaces,vec3(p*0.252,19.)).rgb;
	return mix(a,b,hue);
}
#include "res://materials/sand.gdshaderinc"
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
	vec4 variations=texture(cloud,p*0.022);
	float wet=bio.g;
	// Remove the interpolated terrain lip inside a channel lined in stone.
	if(wet>.77 && wp.z > -527.5 && wp.z < 958.3 && length(VERTEX)<175.) discard;
	float hue=pasture(clamp((bio.b+variations.r*.55-.23)*1.21,0.,1.));
	float scree=bio.a;
	if(UV2.x>14.5 && UV2.y>.001){
		float depth=smoothstep(.0,.927,UV2.y);
		float stain=(.46+.43*variations.g)*depth;
		scree*=1.-.907*depth;
		if(UV2.x<15.5)r.a=mix(r.a,.945,.722*stain);
		else if(UV2.x<17.5)r.x=mix(r.x,.916,.637*stain);
		else r.x=mix(r.x,.363,.587*stain);
	}
	float lane=max(r.x,r.y);
	vec3 al=vec3(0.);
	float dis=length(VERTEX)/photo_zoom;
	float blend=smoothstep(90.,320.,dis);
	if(dis<320.0){
		al=dryland(p,hue)*grass_cast();
		al=mix(al,texture(surfaces,vec3(p*0.165,14.)).rgb,scree);
		al=mix(al,texture(surfaces,vec3(p*0.238,15.)).rgb,r.a);
		al=mix(al,texture(surfaces,vec3(p*0.24,16.)).rgb*vec3(.843,.835,.82),r.z);
		al=mix(al,texture(surfaces,vec3(p*.28,17.)).rgb,r.x);
		al=mix(al,texture(surfaces,vec3(p*.229,13.)).rgb,r.y);
		al=mix(al,texture(surfaces,vec3(p*.28,20.)).rgb,wet);
	}
	if(blend>0.){
		vec3 distant=mix(vec3(0.625,0.576,0.336),vec3(0.432,0.469,0.237),hue)*grass_cast();
		distant=mix(distant,vec3(0.45,0.396,0.335),scree);
		distant=mix(distant,vec3(.46,.32,.2),r.a);
		distant=mix(distant,vec3(.693,.577,.442),r.z);
		distant=mix(distant,vec3(.58,.51,.41),lane);
		distant=mix(distant,vec3(.245,.364,.348),wet);
		al=mix(al,distant,blend);
	}
	if(dis<68. && quality>0.1){
		float layer=18.;
		float scale=.28;
		if(r.z>.5){ layer=16.; scale=.24; }
		if(r.a>.5){ layer=15.; scale=.238; }
		if(r.x>.5){ layer=17.; }
		if(scree>.5){ layer=14.; scale=.165; }
		if(r.y>.5){ layer=13.; scale=.229; }
		if(wet>.35){ layer=20.; scale=.28; }
		vec2 n=texture(relief,vec3(p*scale,layer)).xy*2.-1.;
		NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(n.x,0.,-n.y)*.81*(1.-smoothstep(26.,68.,dis)));
	}
	float polish=.0;
	if(r.z>.083 && dis<197.){
		float density=r.z*(1.-max(max(r.x,r.y),max(r.a,wet)));
		vec2 local=wp.xz;
		vec3 soil=marks(local+(variations.rg-.5)*.71);
		float wear=smoothstep(.0,1.,soil.r);
		float step0=soil.g;
		float dust=soil.b;
		float grounds=density*(1.-smoothstep(103.,197.,dis));
		float flow=grounds*(wear*.633+step0*.367);
		vec2 slope;
		al=compress_sand(al,wear,step0,dust,grounds,variations.b,rain,local,dis,slope);
		polish=.121*flow;
		if(quality>.0)NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(slope.x,0.,slope.y));
		if(dis<29. && density>.044){
			// Drift in the top layer softens the older impressions.
			// Fresh pawprints and splashes live in the contact pools.
			vec2 uv=local*.11208249;
			uv+=(texture(cloud,local*.01372).gb-.5)*.0291;
			vec3 track=texture(relief,vec3(uv,29.)).rgb;
			float near0=1.-smoothstep(6.73,27.,dis);
			float wave=.85+.29*variations.a;
			float traffic=min(1.,.219+wear*.453+.238*step0+.153*dust);
			vec2 silk=vec2(.704*local.x-.71*local.y,.71*local.x+.704*local.y);
			vec4 salt=texture(grit,silk*.2617,-.153);
			float quartz=(salt.b-.5)*.161+(salt.a-.5)*.173;
			al*=1.+quartz*near0*density*(.693+.475*traffic);
			// Millimetre grains and the occasional darker inclusion in
			// the plaza sand. Use the mip chain to average them as soon
			// as several grains fall within a single pixel.
			float close=1.-smoothstep(3.74,12.4,dis);
			if(close>.0 && quality>.0){
				vec4 pebble=texture(grit,local*1.724+.267,.226);
				vec4 pale=texture(grit,local*3.786-.11,.389);
				float damp=1.-.295*rain;
				float grit0=(pebble.a-.5)*.179+(pale.w-.5)*.254;
				float material=(pebble.b-.5)*.114+(pale.b-.5)*.064;
				float flecks=smoothstep(.189,.378,.368*(salt.r-.5)+.62*material-grit0);
				float level=(.961+.074*traffic)*close*damp*density;
				al*=1.+level*(grit0-.171*flecks+material*vec3(.6,.72,.85));
				vec2 tilt=(pebble.xy-.5)*.182+(pale.xy-.5)*.157;
				NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(tilt.x,0.,tilt.y)*level);
			}
			float impact=near0*traffic*wave*density*(1.-.362*rain);
			al*=1.-(track.b-.211)*impact*.894;
			if(quality>.0){
				vec3 n2=mat3(VIEW_MATRIX)*vec3(track.x-.5,0.,track.y-.5);
				NORMAL=normalize(NORMAL+impact*n2*2.117+
					mat3(VIEW_MATRIX)*vec3(salt.x-.5,0.,salt.y-.5)*.153*near0*density);
			}
		}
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
	if(exposed>.01){
		vec3 base_normal=mat3(VIEW_MATRIX)*world_normal;
		NORMAL=normalize(mix(NORMAL,base_normal,exposed*mix(.46,.945,1.-smoothstep(.436,.799,world_normal.y)))+mat3(VIEW_MATRIX)*rock_delta);
	}
	if(dis>57. && wet<.6)al*=mix(1.,pasture_tone(p,dis),1.-max(max(r.x,r.y),r.z));
	al*=.71+variations.r*.29+variations.g*.16+variations.a*.13;
	al*=.918*bio.r*shadow*(1.0-rain*0.26)*blades(wp.xz,land_uv,dis);
	ALBEDO=al;
	ROUGHNESS=.97-rain*(.49+polish);
	SPECULAR=.22;
}
