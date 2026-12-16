shader_type spatial;
render_mode diffuse_lambert,cull_disabled,specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define STONE_LIGHT
#define OUTER_SLOPES
#define SCENIC_SUN
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/valley.gdshaderinc"
#include "res://materials/upland.gdshaderinc"

uniform sampler2D highlands:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D cropland:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D masks:filter_linear_mipmap,repeat_disable;
uniform sampler2D biome:filter_linear_mipmap,repeat_disable;
varying vec3 wp;
varying float shadow;
// Packed neighbourhoods in a single data texture. Distances are in
// metres. Only direct light receives the long shadow. The small contact
// softening under a trunk remains even on the sunless side of a slope.
uniform sampler2D rootshade:filter_nearest,repeat_disable;
uniform vec4 beyond=vec4(.0);
uniform float quality=1.;
vec4 root_record(int n){
	return round(texelFetch(rootshade,ivec2(n%1024,n/1024),0)*255.);
}
float prism(vec2 p,vec2 axis,vec2 half_size,float distance_out){
	vec2 edge=abs(p+axis*(.5*distance_out))-half_size-abs(axis)*(.5*distance_out);
	vec2 normal=vec2(axis.y,-axis.x);
	float lateral=abs(dot(normal,p))-dot(abs(normal),half_size);
	return max(lateral,max(edge.x,edge.y));
}
vec2 basin(vec3 p,float dis,vec2 gradient_xz,float blur){
	vec2 address=p.xz*.125+400.;
	ivec2 tile=clamp(ivec2(floor(address)),ivec2(0),ivec2(799));
	vec4 list=root_record(tile.y*800+tile.x);
	if(list.a<.5)return vec2(1.);
	int first=int(dot(list.rgb,vec3(1.,256.,65536.)));
	vec2 here=(fract(address)-.5)*8.;
	vec2 axis=dot(beyond.xy,beyond.xy)<1.e-7?vec2(1.,.0):beyond.xy;
	float rise=clamp(beyond.z+dot(axis,gradient_xz),.011,22.);
	float local=.0;
	float cast=.0;
	for(int k=0;k<16;k++){
		if(k>=int(list.a))break;
		vec4 place=root_record(first+2*k);
		vec4 key=root_record(first+2*k+1);
		if(quality<.5 && key.w==1.)continue;
		vec2 delta=here-(place.xz+256.*place.yw-32768.)*.001;
		float radial=length(delta);
		float contact=.0;
		float umbra=.0;
		if(key.w==2.){
			vec2 dim=key.xy*.02;
			float angle=key.z*(3.14159265/255.);
			vec2 u=vec2(cos(angle),sin(angle));
			vec2 v=vec2(-u.y,u.x);
			vec2 foundation=vec2(dot(u,delta),dot(v,delta));
			vec2 direction=vec2(dot(u,axis),dot(v,axis));
			vec2 outside=max(abs(foundation)-dim,vec2(.0));
			contact=.354*(1.-smoothstep(.053,1.57,length(outside)));
			vec2 eave=dim+vec2(.399,.49);
			float body=prism(foundation,direction,eave,3.03/rise);
			float roof=prism(foundation,direction,vec2(eave.x,.077),(3.03+1.23*eave.y)/rise);
			float edge=min(body,roof);
			float width=.319+blur+.056*length(outside);
			umbra=.742*(1.-smoothstep(-width,width,edge))*(1.-smoothstep(13.,20.,radial));
		}else{
			float scale0=max(.075,key.x*.005);
			float dist=radial/scale0;
			float along=-dot(delta,axis)/scale0;
			float across=abs(dot(delta,vec2(axis.y,-axis.x)))/scale0;
			if(key.z==0.){
				contact=.362*(1.-smoothstep(.255,1.185,dist));
				float length0=.633/rise;
				float w=.226+blur/scale0;
				float gap=length(vec2(along-clamp(along,.0,length0),across));
				umbra=.674*(1.-smoothstep(.68-w,.68+w,gap))*(1.-smoothstep(1.77,2.97,dist));
			}else{
				contact=.303*(1.-smoothstep(.061,1.47,dist))+.127*(1.-smoothstep(.53,3.2,dist));
				bool alder=key.z>1.5;
				float radius=alder?2.43:3.06;
				float center=alder?6.68:4.46;
				float extent=alder?4.35:2.51;
				float dy=along*rise-center;
				float crown=dy*dy/(extent*extent+rise*rise*radius*radius)+across*across/(radius*radius);
				float trunk=(1.-smoothstep(.068,.37+blur/scale0,across))*step(.0,along)*(1.-smoothstep(.0,center,along*rise));
				umbra=max(.597*trunk,.513*(1.-smoothstep(.14,1.309,crown)))*(1.-smoothstep(8.72,14.83,dist));
			}
		}
		local=max(local,contact);
		cast=max(cast,umbra);
	}
	float fade=1.-smoothstep(610.,1745.,dis);
	return vec2(1.-local*fade,1.-cast*fade*(1.-rain*.453));
}

void vertex(){
	wp=VERTEX;
	shadow=cover(wp);
	beam=radiance(wp);
}
void fragment(){
	// This is an open height field. A grazing ray can meet the reverse
	// face of the narrow join between neighbouring levels. Light that
	// sample with its upward terrain normal, as on the adjacent patch.
	if(!FRONT_FACING)NORMAL=-NORMAL;
	float radius=max(abs(wp.x),abs(wp.z));
	float dis=length(VERTEX);
	vec2 p=wp.xz+wp.y*vec2(.1,.31);
	vec4 variations=texture(cloud,p*.022);
	vec4 grain=texture(cloud,p*.0047);
	vec4 noise=texture(cloud,p*.00064);
	vec4 ground=texture(highlands,wp.xz/13824.+.5);
	vec4 crop=texture(cropland,wp.xz/6400.+.5);
	float close=1.-smoothstep(2880.,3190.,radius);
	float model=1.-smoothstep(5700.,6905.,radius);
	float boundary=1.-smoothstep(1440.,1485.,radius);
	float neck=smoothstep(180.,1027.,dis);
	float edge=1.-smoothstep(1440.,1485.+249.*neck,radius);
	float fringe=1.-smoothstep(1447.,1618.+211.*smoothstep(195.,1290.,dis),radius);
	vec4 grit0=texture(grit,p*.000772);
	vec4 grit1=texture(grit,vec2(.62*p.x-.78*p.y,.78*p.x+.62*p.y)*.001831);
	vec4 grit2=texture(grit,p*.00561);
	vec4 rock_detail=mix(grit0,grit1,.585);
	rock_detail=mix(rock_detail,grit2,.43*(1.-smoothstep(205.,1470.,dis)));

	// Narrow gullies retain ground cover in dry weather. On exposed rock
	// the bands run across a contour and retain the colour of the stone.
	float height=wp.y+.071*wp.x-.043*wp.z;
	float veins=sin(.722*height+13.*grain.r+19.*noise.g);
	float gullies=mix(COLOR.r,ground.b,model)+.31*noise.r-.158+.221*(grain.a-.5);
	float rock=mix(COLOR.g,ground.a,model);
	rock=smoothstep(-.11,1.09,rock+.63*(grain.g-.5)+.281*(variations.b-.5)+.073*veins+.44*(rock_detail.a-.5));
	float moist=pasture(clamp(gullies+(variations.r-.453)*.47,.0,1.));
	vec3 grass=mix(vec3(.628,.547,.321),vec3(.359,.429,.213),moist)*grass_cast();
	grass*=1.-.192*smoothstep(.54,1.,gullies);
	vec3 pasture_base=mix(vec3(.625,.576,.336),vec3(.432,.469,.237),pasture(.549))*grass_cast();
	grass=mix(grass,pasture_base,.443*fringe);
	vec3 stone=mix(vec3(.381,.349,.33),vec3(.548,.407,.291),smoothstep(.36,.81,noise.b));
	stone*=.93+.074*veins+.23*(grain.r-.45);
	vec3 al=mix(grass,stone,rock);

	if(radius<3210.){
		float age=clamp((crop.b-.32)*1.52,.0,1.);
		vec3 soil=mix(vec3(.377,.259,.169),vec3(.538,.389,.242),age);
		vec3 leaf=mix(vec3(.324,.434,.141),vec3(.568,.506,.23),age);
		if(season<.5 && age>.75)leaf=vec3(.576,.343,.196);
		float stage=season<.5?.73:(season<1.5?.04:(season<2.5?.19:.779));
		al=mix(al,mix(soil,leaf,stage),close*smoothstep(.0,.363,crop.b));
		al=mix(al,vec3(.614,.53,.407),close*crop.g);
		al=mix(al,vec3(.19,.358,.368),close*crop.r);
		al*=mix(1.,crop.a,close);
	}
	al=mix(al,vec3(.699,.632,.548),COLOR.b*.66);
	al*=(.877+.041*fringe)+(.55*noise.a+.58*grain.b+.23*variations.a-.68)*.477;
	float tint=mix(rock_detail.b,rock_detail.a,rock);
	float relief=.568+.417*rock;
	al*=1.+(tint-.5)*relief;
	// Continue the last texels of the inner terrain through the join.
	if(edge>.0){
		vec2 sample_point=wp.xz-sign(wp.xz)*max(abs(wp.xz)-1440.,.0)*(1.8*neck);
		vec2 border=sample_point/2881.+.5;
		vec4 m=texture(biome,border);
		vec4 r=texture(masks,border)*boundary;
		float water=pasture(clamp((m.b+variations.r*.55-.23)*1.21,0.,1.));
		vec3 inner=mix(vec3(.625,.576,.336),vec3(.432,.469,.237),water)*grass_cast();
		inner=mix(inner,vec3(.45,.396,.335),m.a);
		inner=mix(inner,vec3(.46,.32,.2),r.a);
		inner=mix(inner,vec3(.58,.51,.41),max(r.x,r.y));
		inner=mix(inner,vec3(.245,.364,.348),m.g*boundary);
		float strength=mix(1.,m.r,boundary);
		float keep=1.-close*(1.-boundary)*max(max(crop.r,crop.g),crop.b);
		al=mix(al,.918*inner*strength*pasture_tone(p,dis),edge*keep);
	}
	vec3 gradient=vec3((ground.x-.5)/.434,1.,(ground.y-.5)/.434);
	gradient.xz+=(grain.rb-.5)*(.406+.711*rock)+(variations.ga-.5)*.412;
	gradient.xz+=(rock_detail.rg-.5)*(.72+1.12*rock);
	vec3 field_normal=mat3(VIEW_MATRIX)*normalize(gradient);
	NORMAL=normalize(mix(NORMAL,field_normal,model*(.886-.785*boundary)));
	al*=.71+variations.r*.29+variations.g*.16+variations.a*.13;
	vec3 dx=dFdx(wp);
	vec3 dz=dFdy(wp);
	float blur=min(.87,.44*(length(dx)+length(dz)));
	basin_shade=1.;
	if(radius<3200. && dis<1745.){
		// Sample the continuous slope field so a long penumbra can
		// cross a triangle boundary without a sudden change in length.
		vec2 hillside=(ground.xy-.5)/.434;
		vec2 shade=basin(wp,dis,hillside,blur);
		al*=shade.x;
		basin_shade=shade.y;
	}
	ALBEDO=al*shadow*(1.-rain*.26);
}
