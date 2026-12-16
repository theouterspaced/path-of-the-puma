shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://materials/shared.gdshaderinc"
#define ROOM_LIGHT
#include "res://materials/ridges.gdshaderinc"
uniform sampler2D fibers:repeat_enable,filter_linear_mipmap;
uniform float near_fade=.57;
uniform float daylight=1.;
uniform vec2 focus=vec2(0.);
uniform float exposure=1.;
uniform vec2 wet_coat=vec2(0.);
uniform vec4 stains[8];
uniform int runoff_count=0;
uniform vec4 wet_feet=vec4(0.);
varying vec3 rest;
varying float kind;
varying float shade;
#include "res://materials/inside.gdshaderinc"
// Contact bends the outer hairs backwards against the fired clay.
// Limit the correction to the whiskers, leaving the muzzle untouched.
uniform vec4 jar_first=vec4(0.);
uniform vec4 jar_second=vec4(0.);
vec3 brush(vec3 point,vec4 jar,float extent) {
	if(jar.w<.05) return point;
	float height=(point.y-jar.y)/jar.w;
	if(height>1.002 || height<-.16) return point;
	vec2 r=point.xz-jar.xz;
	float gap=length(r);
	if(gap<.0003 || gap>.40*jar.w+.021) return point;
	float width=.313;
	width-=.036*smoothstep(.438,.534,height);
	width-=.066*smoothstep(.537,.636,height);
	width-=.110*smoothstep(.633,.710,height);
	width+=.078*smoothstep(.849,.910,height);
	float depth=(width+.009)*jar.w-gap;
	float soften=1.-smoothstep(.926,.989,height);
	vec2 shift=r/gap*max(0.,depth)*soften*extent;
	return point+vec3(shift.x,0.,shift.y);
}
void vertex() {
	rest=vec3(UV.x,UV2.x,UV.y);
	kind=UV2.y;
	vec3 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	if(kind>3.85 && kind<4.15 && rest.z<-.708 && jar_first.w>.05) {
		float end=smoothstep(.058,.112,abs(rest.x));
		vec3 clear=brush(brush(world,jar_first,end),jar_second,end);
		VERTEX+=transpose(mat3(MODEL_MATRIX))*(clear-world);
		world=clear;
	}
	beam=radiance(world);
	shade=cover(world);
	incoming=vec4(.0,.0,.0,1.);
	gate_transmission=1.;
	interior=vec2(.0,1.);
	if(hall_count>0){
		vec3 n=normalize(mat3(MODEL_MATRIX)*NORMAL);
		incoming=within_hall(0,world,n,gate_transmission,interior);
		if(hall_count>1&&interior.x<.001){
			incoming=within_hall(1,world,n,gate_transmission,interior);
		}
	}
}
void fragment(){
	float d=length(VERTEX);
	if (d<near_fade) {
		float grain=fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));
		if (smoothstep(near_fade*.27,near_fade,d)<grain) discard;
	}
	vec3 c=COLOR.rgb;
	float spec=.22;
	float rough=.83;
	if(kind<.35){
		// The short outer hairs flow away from the muzzle, down each paw
		// and back towards the tail. All coordinates live in rest space.
		vec3 P=rest;
		float legs=(1.-smoothstep(.28,.44,P.y))*(1.-smoothstep(.47,.58,P.z));
		float head=1.-smoothstep(-.697,-.541,P.z);
		vec4 grain=texture(cloud,vec2(P.x+P.z,P.y)*.78);
		c*=.871+grain.r*.105+grain.g*.096+grain.a*.058;
		if(d<6.4){
			vec2 comb=vec2((P.x+.352*P.y+P.z*.241)*4.7,(P.z-.37*P.y)*3.9);
			float growth=texture(fibers,comb).r-.5;
			float spine=smoothstep(.538,.645,P.y)*(1.-smoothstep(.063,.16,abs(P.x)));
			if(spine>.001){
				vec2 part=vec2(P.x*(1.56-.3*P.z)+.061*P.y,P.z-.85*abs(P.x));
				growth=mix(growth,texture(fibers,part*vec2(3.22,3.87)).r-.5,spine);
			}
			float tail=smoothstep(.454,.64,P.z);
			if(tail>.001){
				// Unroll the coat around the curved shaft. Correct the texture
				// gradients where the ends of the circumference meet.
				float angle=atan(kind,P.x+.000001)*.159154943;
				vec2 tail_uv=vec2(angle+.014*P.z,P.z*2.79);
				vec2 a=dFdx(tail_uv);
				vec2 b=dFdy(tail_uv);
				a.x-=round(a.x);
				b.x-=round(b.x);
				float strand=textureGrad(fibers,tail_uv,a,b).r-.5;
				growth=mix(growth,strand*.838,tail);
			}
			if(legs>.001){
				vec2 leg=vec2((P.x+P.z*.69)*5.3,P.y*4.59);
				growth=mix(growth,texture(fibers,leg).r-.5,legs);
			}
			if(head>.001){
				vec2 crown=vec2(atan(P.y-.653,abs(P.x)+.00005)*.389,length(vec3(P.x,P.y-.653,(P.z+.827)*.896))*4.72);
				float facial=texture(fibers,crown).r-.5;
				float edge=length(vec2(P.x,P.y-.647));
				if(edge<.062){
					float pad=texture(fibers,P.xy*vec2(4.7,4.12)+vec2(.19,.143)).r-.5;
					facial=mix(pad,facial,smoothstep(.022,.062,edge));
				}
				// Winter hair fans upwards inside the cupped ears.
				float ear=smoothstep(.747,.79,P.y)*smoothstep(.057,.083,abs(P.x))*smoothstep(-.684,-.637,P.z);
				if(ear>.001){
					vec2 locks=vec2((abs(P.x)-.099)*(1.+(P.y-.789)*9.)+P.z*.216,P.y);
					float down=texture(fibers,locks*vec2(6.13,2.43)).r-.5;
					facial=mix(facial,down*1.29,ear);
				}
				growth=mix(growth,facial,head);
			}
			c*=1.+growth*(1.-smoothstep(2.12,6.4,d))*(.611+head*.197);
			c+=vec3(.068,.052,.036)*smoothstep(.225,.456,growth);
			// Individual follicles at the base of the whiskers.
			float row=(P.y-.609)*182.+abs(P.x)*39.1;
			float col=(abs(P.x)-.022)*132.+floor(row)*.29;
			float fleck=length(fract(vec2(col,row))-.5);
			if(P.z<-.797 && row>1.33 && row<5.21 && abs(P.x)>.021 && abs(P.x)<.053)
				c*=mix(.473,1.,smoothstep(.09,.263,fleck));
		}
		float rim=pow(clamp(1.-max(dot(VIEW,NORMAL),.0),.0,1.),3.);
		c+=rim*.086*vec3(1.,.84,.61);
		rough=.82;
		spec=.169;
		// Local staining on the paw that touched a narrow rivulet.
		// The coordinates stay on that leg when the wrist swings.
		float pad_water=0.;
		if(P.y<.141){
			vec2 pair=P.z<.0?wet_feet.xy:wet_feet.zw;
			float amount=P.x>.0?pair.x:pair.y;
			float level=.023+.049*amount+.044*(grain.r-.5);
			pad_water=amount*(1.-smoothstep(level-.029,level+.046,P.y));
		}
		// Spray reaches the pelt locally. The stain widens on the way
		// down and gathers at the tips of the longer guard hairs.
		if(runoff_count>0){
			float irregular=(grain.g-.433)*.031;
			for(int i=0;i<8;i++){
				if(i>=runoff_count)break;
				vec4 src=stains[i];
				vec3 delta=P-src.xyz;
				float below=clamp(-delta.y,.0,.42);
				float slide=max(.0,below-.052);
				float side=max(.0,abs(delta.x)-min(.137,below*1.86));
				float grip=delta.z+(.013*sin(P.y*14.+src.z*103.))+.047*slide;
				float dist=length(vec3(side*.787,grip,max(delta.y,slide*.31)));
				float size=.081+.051*src.w+irregular;
				pad_water=max(pad_water,src.w*(1.-smoothstep(size*.46,size+.059,dist)));
			}
		}
		if(max(wet_coat.y,pad_water)>.0){
			float edge=wet_coat.x+(grain.g-.5)*.111;
			float wet=max(pad_water,wet_coat.y*(1.-smoothstep(edge-.132,edge+.062,P.y)));
			float locks=texture(fibers,vec2(P.x+P.z*.926,P.y)*vec2(1.74,.738)).r;
			c*=1.-wet*(.244+.149*locks);
			rough-=wet*(.19+.241*locks);
			spec+=wet*.17;
		}
	} else if(kind<1.5){
		rough=.68;
		spec=.14;
	} else if(kind<2.5){
		// A circular pupil under the slant of the eyelids. A thin corneal
		// reflection remains visible on the dark upper half of the iris.
		vec3 p=vec3(abs(rest.x)-.047,rest.y-.716,rest.z+.747);
		vec2 eye=vec2(p.x*.928+p.z*.37+.00372,p.y-.00046);
		eye/=.01487;
		vec2 iris_pos=eye-focus*vec2(sign(rest.x),1.);
		float dist=length(iris_pos);
		float ang=atan(iris_pos.y,iris_pos.x);
		float fibers_a=sin(49.*ang+sin(23.*ang)*1.833+dist*6.21);
		float fibers_b=sin(142.*ang-dist*11.+sin(39.*ang+2.33*dist)*3.11);
		float fine=sin(73.*ang+smoothstep(.16,.88,dist)*1.89)*.031+sin(103.*ang+dist*7.34)*.047;
		float flecks=clamp(fibers_a*.174+fibers_b*.15+fine,-.24,.39);
		float spread=mix(.765,.523,daylight*mix(exposure,interior.y,interior.x)*(.676+.324*beam));
		float dilate=smoothstep(spread-.023,spread+.026,dist);
		float rim=1.-smoothstep(.831,1.,dist);
		float fade=clamp(.81-.72*eye.y,.27,1.);
		vec3 iris=mix(vec3(.319,.342,.227),vec3(.551,.453,.253),1.-smoothstep(.51,.868,dist+flecks*.29));
		iris*=fade*(.974+flecks);
		iris*=.75+.25*smoothstep(.49,.574,dist+fine);
		c=mix(vec3(.019,.014,.011),iris,rim*dilate);
		float gleam=1.-smoothstep(.048,.159,length(eye-vec2(-.258*sign(rest.x),.194)));
		float sky=smoothstep(.0,.26,eye.y);
		vec3 light=vec3(.493,.654,.813)*sky*(.073+.137*smoothstep(.44,.63,eye.y));
		EMISSION=c*.195+light*(.234+.719*daylight)+vec3(.87,.924,.981)*gleam*(.48+.55*daylight);
		rough=.226;
		spec=.421;
	} else if(kind<3.50){
		EMISSION=c*.83;
	} else if(kind<4.5){
		EMISSION=c*.08;
	} else {
		float pores=texture(cloud,rest.xy*31.).g;
		c*=.821+.323*pores;
		spec=.28;
		rough=.44;
	}
	ALBEDO=c*shade*(1.-rain*.17)*mix(1.,exposure,beam*(1.-interior.x))*incoming.w;
	EMISSION=EMISSION*mix(.62,1.,interior.y)+c*incoming.xyz;
	ROUGHNESS=rough*(1.-rain*.3);
	SPECULAR=spec;
}
