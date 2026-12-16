shader_type spatial;
render_mode unshaded,depth_draw_never,depth_test_disabled,shadows_disabled,cull_front,fog_disabled;
uniform sampler2D soil:hint_depth_texture,filter_nearest,repeat_disable;
uniform sampler2D frames:filter_linear,repeat_disable;
uniform float rows;
uniform mat3 sun_view;
uniform float power;
uniform float rain=.0;
#include "res://materials/slant.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
varying flat vec4 footprint;
varying flat vec2 strength;
varying flat vec4 piece0;
varying flat vec4 piece1;
varying flat vec4 piece2;
varying flat vec4 piece3;
varying flat vec4 piece4;
varying flat vec4 piece5;
varying flat vec4 piece6;
varying flat vec4 piece7;
varying flat vec4 piece8;

vec3 socket_at(float joint,float frame,vec3 xyz){
	vec2 a=vec2((joint*3.+.5)/96.,(frame+.5)*rows);
	vec2 offset=vec2(1./96.,.0);
	vec4 e=vec4(xyz,1.);
	return vec3(dot(textureLod(frames,a,.0),e),dot(textureLod(frames,a+offset,.0),e),
		dot(textureLod(frames,a+2.*offset,.0),e));
}
vec3 location(vec3 t,float joint,vec3 point){
	vec3 from=socket_at(joint,t.x,point);
	if(t.z>.001 && t.y>=.0)from=mix(from,socket_at(joint,t.y,point),t.z);
	return from;
}
void vertex(){
	vec3 centre=MODEL_MATRIX[3].xyz;
	float sy=max(.1,length(MODEL_MATRIX[1].xyz));
	mat3 basis=mat3(MODEL_MATRIX)*(1./sy);
	vec4 code=INSTANCE_CUSTOM;
	int nib=int(code.w);
	int sub=int(COLOR.a);
	code.xy+=vec2(float((nib>>8)&1),float((nib>>9)&1))*2048.;
	code.xy+=vec2(float(sub&31),float((sub>>5)&31))*(1./32.);
	int group=nib&255;
	int stairs=code.y<.0?int(round(-code.y*32.))-1:0;
	float fade=1.-float(int(COLOR.b)>>2)/511.;
	int feet=int(COLOR.r)+(int(COLOR.g)<<11)+((int(COLOR.b)&3)<<22);
	bool herd=group>=17;
	vec3 body[12];
	if(herd){
		for(int i=0;i<4;i++){
			float x=i%2==0?-.131:.131;
			body[i]=location(code.xyz,float(11+4*i),vec3(x,.051,i<2?.411:-.326));
			body[i+4]=location(code.xyz,float(10+4*i),vec3(x,.403,i<2?.377:-.432));
		}
		body[8]=location(code.xyz,0.,vec3(.0,.895,-.339));
		body[9]=location(code.xyz,0.,vec3(.0,.882,.334));
		body[10]=location(code.xyz,1.,vec3(.0,1.216,.526));
		body[11]=location(code.xyz,3.,vec3(.0,group==19?1.488:1.566,.694));
	} else {
		for(int i=0;i<2;i++){
			float s=i==0?-1.:1.;
			body[i]=location(code.xyz,float(12+i),vec3(.086*s,.052,.044));
			body[i+2]=location(code.xyz,float(10+i),vec3(.089*s,.47,.002));
			body[i+7]=location(code.xyz,float(6+i),vec3(.242*s,1.085,-.029));
			body[i+9]=location(code.xyz,float(18+i),vec3(.222*s,.779,.088));
		}
		body[4]=location(code.xyz,.0,vec3(.0,.782,.0));
		body[5]=location(code.xyz,2.,vec3(.0,1.227,-.017));
		body[6]=location(code.xyz,3.,vec3(.0,1.534,.0));
		body[11]=location(code.xyz,2.,vec3(.0,1.151,-.271));
	}
	vec3 up=normalize(vec3(basis[0].y,basis[1].y,basis[2].y));
	vec3 axis=vec3(up.z,.0,-up.x);
	vec3 lower=vec3(15.);
	vec3 upper=vec3(-15.);
	for(int i=0;i<12;i++){
		vec3 p=body[i];

		float flex=herd?smoothstep(.93,1.438,p.y):smoothstep(.142,.756,p.y);
		vec3 lever=p-vec3(.0,herd?.981:.227,.0);
		vec3 pivot=cross(axis,lever);
		p+=flex*(pivot+cross(axis,pivot)/(1.+up.y));
		// The packed lift is in world metres. Follow the same vertical
		// and horizontal correction as each foot over a tread.
		vec3 at=basis*p;
		if(i<(herd?4:2)){
			float lift=float((((feet>>(6*i))&63)^32)-32)/128.;
			float along=herd?float((((stairs>>(4*i))&15)^8)-8)/45.:float((((stairs>>(8*i))&255)^128)-128)/598.;
			at.xz+=basis[2].xz*along;
			at.y+=lift/sy;
		}
		at=sun_view*at;
		float width=herd?(i<8?.095:(i<=9?.358:.145)):(i<4?.129:(i==4 || i==5 || i==11?.232:.138));
		lower=min(lower,at-vec3(width));
		upper=max(upper,at+vec3(width));
		body[i]=at;
	}
	// Pack four points into three varying vectors to leave space for
	// the renderer on low-end OpenGL hardware.
	piece0=vec4(body[0],body[1].x);
	piece1=vec4(body[1].yz,body[2].xy);
	piece2=vec4(body[2].z,body[3]);
	piece3=vec4(body[4],body[5].x);
	piece4=vec4(body[5].yz,body[6].xy);
	piece5=vec4(body[6].z,body[7]);
	piece6=vec4(body[8],body[9].x);
	piece7=vec4(body[9].yz,body[10].xy);
	piece8=vec4(body[10].z,body[11]);
	vec3 middle=centre+vec3(.0,sy,.0);
	float open_air=radiance(middle)*sunward(middle,21.,.16,1.);
	strength=vec2(float(group),fade*power*open_air);
	footprint=vec4(centre,1./sy);
	float reach=min(12.,2.56/max(.057,sun_view[1].z));
	lower-=vec3(.128,.128,reach);
	upper+=vec3(.128);
	vec3 ray=mix(lower,upper,VERTEX);
	vec3 up0=sun_view[1];
	float high=dot(up0.xy,ray.xy);
	float h=min(1.821,max(.76,1.814/sy));
	float ground=(-.713-high)/max(.063,up0.z);
	float shoulder=(h-high)/max(.063,up0.z);
	ray.z=clamp(ray.z,ground,shoulder);
	vec3 world=centre+(ray*sun_view)*sy;
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(world,1.);
}
float trace_body(vec3 v,vec3 a,vec3 b,float ra,float rb){
	vec2 line=b.xy-a.xy;
	float t=clamp(dot(v.xy-a.xy,line)/max(.00001,dot(line,line)),.0,1.);
	vec3 d=mix(a,b,t)-v;
	float r=mix(ra,rb,t);
	float soft=min(.103,.021+.02*max(.0,d.z));
	return smoothstep(.361*r,.031+1.028*r,d.z)*(1.-smoothstep(r-soft,r+soft,length(d.xy)));
}
void fragment(){
	vec4 a=vec4(SCREEN_UV,textureLod(soil,SCREEN_UV,.0).r,1.);
	bool behind=a.z<FRAGCOORD.z-.0000003;
	a.xyz=a.xyz*2.-1.;
	vec4 view=INV_PROJECTION_MATRIX*a;
	vec3 sight=mat3(INV_VIEW_MATRIX)*(view.xyz/view.w);
	// Only take light away from surfaces which face the source.
	vec3 surface=cross(dFdx(sight),dFdy(sight));
	float facing=(sun_view*surface).z*inversesqrt(max(1.e-18,dot(surface,surface)));
	if(dot(surface,sight)>.0)facing=-facing;
	vec3 local=sight+(CAMERA_POSITION_WORLD-footprint.xyz);
	local*=footprint.w;
	if(behind || facing<=.01 || local.y>1.794 || local.y< -.71 || strength.y<.01)discard;
	vec3 v=sun_view*local;
	vec3 p[12];
	p[0]=piece0.xyz;
	p[1]=vec3(piece0.w,piece1.xy);
	p[2]=vec3(piece1.zw,piece2.x);
	p[3]=piece2.yzw;
	p[4]=piece3.xyz;
	p[5]=vec3(piece3.w,piece4.xy);
	p[6]=vec3(piece4.zw,piece5.x);
	p[7]=piece5.yzw;
	p[8]=piece6.xyz;
	p[9]=vec3(piece6.w,piece7.xy);
	p[10]=vec3(piece7.zw,piece8.x);
	p[11]=piece8.yzw;
	bool herd=strength.x>16.5;
	float amount=.0;
	if(herd){
		float r=abs(strength.x-18.)<.5?.342:.255;
		amount=trace_body(v,p[8],p[9],r,r);
		amount=max(amount,trace_body(v,p[9],p[10],.174,.115));
		amount=max(amount,trace_body(v,p[10],p[11],.107,.139));
		for(int i=0;i<4;i++){
			amount=max(amount,trace_body(v,p[i],p[i+4],.048,.057));
			amount=max(amount,trace_body(v,p[i+4],p[i<2?9:8],.064,.139));
		}
	} else {
		bool skirt=(mod(strength.x,2.)>.5) != (strength.x>8.5);
		amount=trace_body(v,p[4],p[5],.173,.194);
		if(abs(strength.x-4.5)<.6)amount=max(amount,trace_body(v,p[5],p[11],.191,.207));
		amount=max(amount,trace_body(v,p[5],p[6],.071,(strength.x>12.5 && strength.x<14.5?.148:.116)));
		// Follow the hem as the fabric swings with the knees.
		vec3 hem=mix(p[0]+p[1],p[2]+p[3],skirt?.579:1.321)*.5;
		amount=max(amount,trace_body(v,hem,p[4],skirt?.19:.178,.175));
		for(int i=0;i<2;i++){
			amount=max(amount,trace_body(v,p[i],p[i+2],.054,skirt?.098:.062));
			amount=max(amount,trace_body(v,p[i+2],p[4],.084,.126));
			amount=max(amount,trace_body(v,p[5],p[i+7],.178,.072));
			amount=max(amount,trace_body(v,p[i+7],p[i+9],.066,.05));
		}
	}
	ALBEDO=vec3(.046,.047,.064);
	ALPHA=amount*.363*strength.y*smoothstep(.01,.342,facing);
}
