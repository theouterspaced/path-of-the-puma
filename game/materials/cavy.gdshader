shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://materials/shared.gdshaderinc"
#define ROOM_LIGHT
#include "res://materials/ridges.gdshaderinc"

uniform sampler2D fibers:repeat_enable,filter_linear_mipmap;
uniform float daylight=1.;
uniform float stone_detail=1.;
uniform vec3 sun=vec3(.4,.5,.3);
#include "res://materials/doorways.gdshaderinc"
varying vec3 wp;
varying vec3 face;
varying vec3 rest;
varying vec3 dye;
varying flat float tag;
varying flat float pattern;
varying flat float room;
varying float sun_mask;

mat2 twist(float a){
	float s=sin(a);
	float c=cos(a);
	return mat2(vec2(c,s),vec2(-s,c));
}
// Positive travel during swing, constant velocity backwards in stance.
// The heel rises before the toes leave the floor. The front and back
// diagonals break into a short, suspended gallop at high speed.
vec2 tread(float phase,float run,float rate,bool rear){
	float d=fract(phase);
	float stance=mix(.589,.364,rate);
	float u=clamp((d-stance)/(1.-stance),.0,1.);
	float step_len=run*.196;
	float travel=.5*stance-d;
	travel+=u*u*(3.-2.*u);
	float lift=sin(u*3.14159265)*run*(rear?.021:.017);
	return vec2(lift,travel*step_len);
}
void vertex(){
	rest=VERTEX;
	dye=CUSTOM0.rgb;
	tag=round(UV2.x);
	pattern=round(COLOR.r);
	float q=INSTANCE_CUSTOM.w;
	room=q==.0?.0:-32.-(q>.0?q-1.:2047.-q);
	if(tag<17.5){
		float t=game_time+pattern*7.531;
		float pace=INSTANCE_CUSTOM.x;
		float run=INSTANCE_CUSTOM.y;
		float watch=INSTANCE_CUSTOM.z;
		float rate=smoothstep(.58,.982,run);
		float side=sign(rest.x);
		float high=max(.0,watch);
		float feed=max(.0,-watch);
		float sniff=sin(21.84*t+.73*sin(t*3.7));
		float breath=sin(8.16*t+.946*sin(1.067*t));
		float quiet=(1.-smoothstep(.0,.895,run));
		bool limb=tag>=10.5 && tag<14.5;
		float raised=.0;
		if(limb){
			bool rear=tag==12.||tag==14.;
			bool toes=tag>=13.;
			float turn=(side>.0?.5:.0)+(rear?.5:.0);
			float gallop=(side>.0?.127:.0)+(rear?.497:.0);
			float foot=mix(turn,gallop,rate);
			vec2 offset=tread(pace+foot,run,rate,rear);
			float bend=toes?1.:(1.-smoothstep(.012,.051,rest.y));
			VERTEX.yz+=bend*offset;
			raised=(1.-bend);
		}else{
			raised=1.;
		}
		float head=(tag==.0 || tag==1.)?smoothstep(.012,.066,rest.z):(limb?.0:1.);
		// The skin over the shoulders moves with the neck, while the
		// ears and cornea turn rigidly with the head.
		float head_pitch=high*.152-feed*.361+(.011+.016*feed)*sniff+.027*sin(1.794*t)+.032*breath;
		float head_yaw=.159*sin(1.389*t+.9*sin(2.171*t))*(.51+.55*high);
		float angle=head*head_pitch*quiet;
		float yaw=quiet*head*head_yaw;
		float flick=smoothstep(.76,.992,sin(3.16*t+side*2.71))*smoothstep(.32,.95,sin(t*1.781+side));
		if(tag==2.){
			vec3 root=vec3(.027*side,.084,.064);
			mat2 hinge=twist((.27*flick-.215*high+.106*sniff*run)*side);
			VERTEX.xy=root.xy+hinge*(VERTEX.xy-root.xy);
			NORMAL.xy=hinge*NORMAL.xy;
		}
		if(tag==8.||tag==15.||tag==17.||tag==7.||tag<=1.){
			VERTEX.y+=quiet*sniff*(tag==8.?.00071:.00031)*smoothstep(.107,.122,rest.z);
			if(tag==17.)VERTEX.y+=feed*.00044*sin(t*29.3);
		}
		if(tag>=3. && tag<=6.){
			float blink=1.-smoothstep(.0,.077,abs(fract(t*.226)-.51)*4.425);
			VERTEX.y=mix(VERTEX.y,.07487,.973*blink);
			VERTEX.x-=.0019*side*blink;
		}
		vec2 joint=vec2(.068,.042);
		VERTEX.yz=joint+twist(-angle)*(VERTEX.yz-joint);
		NORMAL.yz=twist(-angle)*NORMAL.yz;
		VERTEX.xz=vec2(.0,.042)+twist(yaw)*(VERTEX.xz-vec2(.0,.042));
		NORMAL.xz=twist(yaw)*NORMAL.xz;
		float strength=raised*smoothstep(.014,.063,rest.y);
		VERTEX.y+=quiet*strength*(.00114*breath+.005*head*high-.003*feed);
		VERTEX.x+=side*.00083*strength*quiet*breath*(1.-head);
		float stride=pace*6.2831853;
		float pulse=mix(sin(stride*2.-.48),sin(stride-1.87-rest.z*13.77),rate);
		float rise=.0053+.0081*rate;
		VERTEX.y+=strength*(rise*(.42+.78*pulse)-.0016)*run;
		VERTEX.x+=strength*run*(.0037-.0023*rate)*sin(stride+rest.z*19.);
		VERTEX.z+=strength*run*.0091*rate*sin(stride-1.36)*clamp((rest.z-.005)*10.,-1.,1.);
	}
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	face=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	sun_mask=cover(wp)*(.891+.089*face.y);
	beam=radiance(wp);
}

vec3 hide_tone(vec3 p,float seed,float grain){
	vec3 cream=vec3(.945,.878,.745);
	vec3 sable=vec3(.199,.155,.122);
	vec3 cinnamon=vec3(.715,.391,.172);
	vec3 ash=vec3(.52,.477,.429);
	vec3 brown=vec3(.417,.288,.189);
	float family=mod(seed,11.);
	float side=p.x;
	float line=p.z+grain*.009+.0076*sin(122.*p.y+17.*seed)+.46*p.x;
	float light=(1.-smoothstep(.005,.028,p.y));
	vec3 base=family<1.?brown:(family<2.?ash:(family<3.?sable:(family<4.?cream:cinnamon)));
	if(family>=5.){
		vec3 cheek=family==5.||family==10.?sable:(family==6.?brown:(family==9.?ash:cinnamon));
		vec3 back=family==6.||family==7.?sable:(family==5.?cinnamon:cheek);
		// Irregular white collar and a blaze over the muzzle.
		float collar=smoothstep(.009,.015,abs(line-.034)-.015);
		float head=smoothstep(.023,.038,line);
		float mark=abs(side+.005*sin(84.*p.z+seed)+grain*.008)-.066*(p.z-.056)-.0027;
		float blaze=smoothstep(.001,.005,mark);
		if(family==8.)collar=1.;
		if(family==7.)blaze=1.;
		back=mix(back,cream,(1.-smoothstep(-.071,-.064,line-.78*p.x+.104*p.y)));
		base=mix(cream,mix(back,cheek,head),collar*mix(1.,blaze,head));
	}
	float belly=light*(family==2.?.17:.33);
	return mix(base,cream,belly);
}
void fragment(){
	vec3 p=rest;
	vec3 al=dye;
	float rough=.811;
	float spec=.247;
	vec3 glow=vec3(.0);
	if(tag<1.5 || tag==16. || tag==11. || tag==12.){
		vec2 comb=vec2(p.y-.18*p.z+.139*abs(p.x)+sin(p.z*59.)*.00127,p.z-.21*p.y)*vec2(7.3,4.7);
		float face_mix=smoothstep(.086,.124,p.z)*(1.-smoothstep(.012,.024,abs(p.x)));
		vec2 crown=vec2(p.x,p.z+.197*p.y)*vec2(8.61,4.32);
		vec2 cheek=vec2(p.x+.235*p.z+.07*p.y,p.y+.219*p.z+.014*sin(71.*p.x))*vec2(7.4,4.618);
		float mask=smoothstep(.079,.098,p.y)*(1.-face_mix);
		float grain=mix(texture(fibers,comb).r,texture(fibers,cheek).r,face_mix);
		grain=mix(grain,texture(fibers,crown).r,mask)-.5;
		vec3 tone=hide_tone(p,pattern,grain);
		float rim=1.-max(.0,dot(NORMAL,VIEW));
		al=tone*dye*clamp(1.+1.146*grain+.123*rim*rim,.446,1.71);
	}else if(tag==2.){
		vec3 color=hide_tone(vec3(rest.x,.09,.093),pattern,.0);
		al*=.38+.684*color;
		rough=.692;
	}else if(tag>=3. && tag<=6.){
		rough=.126;
		spec=.933;
		if(tag==6.)glow=al*.197*daylight;
	}else if(tag==8.){
		al*=.87;
		rough=.68;
	}
	gate_transmission=1.;
	if(room< -31.5){
		float direct;
		float reflected;
		al=room_light(room,al,wp,normalize(face),.0,direct,reflected);
		gate_transmission=direct;
		glow+=al*reflected*.946*vec3(.931,.952,1.);
	}
	ALBEDO=al*sun_mask;
	EMISSION=glow;
	ROUGHNESS=rough;
	SPECULAR=spec;
}
