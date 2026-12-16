shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://materials/shared.gdshaderinc"
#define ROOM_LIGHT
#include "res://materials/slant.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/projection.gdshaderinc"
#include "res://materials/blocks.gdshaderinc"
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap,repeat_enable;
uniform int rill_count=0;
uniform vec4 rill_steps[8];
uniform float stone_detail=1.;
uniform float daylight = 1.0;
uniform vec3 sun = vec3(0.4,0.5,0.3);
varying vec3 wp;
#include "res://materials/tufts.gdshaderinc"
varying vec2 straws;
varying float sun_mask;
varying float id;
varying float carve;
varying vec3 world_normal;
uniform sampler2D height_tex:filter_linear,repeat_disable;
uniform sampler2D grit:filter_linear_mipmap,repeat_enable;
// Brush of dry sediment and the splash zone at the foot of a wall.
// Measure from terrain just outside its face, or from the mean river
// surface carried on the inner face of a dressed channel.
vec3 deposits(vec3 base,vec3 point,vec3 n,float slope_id,float stone,float d,vec3 cut,vec3 stain,inout float roughness){
	float face=1.-smoothstep(.346,.737,abs(n.y));
	float detail=face*(1.-smoothstep(23.,59.,d));
	if(detail<.004)return base;
	if(slope_id< -31.5)return base;
	bool stream=slope_id< -2.25 && slope_id> -6.;
	vec2 coord=point.xz+n.xz*.181;
	float footing=textureLod(height_tex,coord/2881.+.5,0.).r;
	float h=stream?slope_id+4.:point.y-footing;
	float amp=stream ? 1. : (stone==4. ? .53 : (stone==1. ? .794 : 1.));
	// Age the surfaces gently. Dark and green stones keep their hue.
	vec2 q=vec2(abs(n.x)>abs(n.z)?point.z:point.x,-point.y);
	vec4 wash=texture(cloud,q*vec2(.118,.027));
	vec4 salt=texture(grit,q*.141);
	float pitting=salt.a-.5;
	float fleck=(salt.b-.516)-pitting*.64+cut.x*.216;
	float streak=(wash.g-.5)*.75+(wash.r-.5)*.47;
	float veil=.527*streak+.25*(stain.b-.5)+.74*fleck+.39*pitting;
	vec3 variation=vec3(.142,.103,.061)*streak+vec3(.118,.062,-.061)*(stain.b-.5);
	variation+=.234*pitting+.103*fleck;
	float ash=smoothstep(.411,.764,wash.b+.181*streak);
	vec3 haze=vec3(.052,.022,-.007)*ash;
	vec3 color=(1.+variation+haze)*base;
	float level=h-.184*veil-.09*(wash.a-.5)+.038*cut.y;
	float foot=1.-smoothstep(.012,.301,level);
	if(stream){
		float strip=h+.067*fleck+.091*streak+.183*(stain.y-.5)-.065*rain;
		float high=1.-smoothstep(.011,.259+rain*.095,strip);
		float soak=1.-smoothstep(.0,.12,strip);
		float stain0=1.-smoothstep(.0,.558,level);
		float grain=smoothstep(.184,.778,salt.b+streak*.279+foot*.123);
		vec3 drift=vec3(.067,.066,.046)*grain*high;
		color*=1.-.171*high-.154*soak-.119*stain0;
		float bank=smoothstep(.019,.067,strip)*(1.-smoothstep(.071,.148,strip));
		color+=drift*(.38+.63*foot)+vec3(.03,.026,.023)*bank*(.32+grain);
		color*=mix(vec3(1.),vec3(.892,.957,.793),grain*stain0);
		roughness-=detail*(.126*high+.17*soak);
	}else{
		float low=1.-smoothstep(.009,.677,level);
		float ground=1.-smoothstep(-.022,.114,level);
		float stain0=smoothstep(.195,.813,salt.a+streak*.318+wash.b*.07);
		color*=1.-.139*low-.115*foot-.071*ground;
		vec3 dust=vec3(.472,.357,.22)*(.95+.53*streak+.459*pitting);
		color=mix(color,dust,(.185*low+.177*foot+.148*ground)*stain0*(1.-rain*.69));
		color*=1.-rain*(.127*low+.226*foot);
		roughness-=detail*rain*.137*low;
	}
	return mix(base,color,amp*detail);
}

#include "res://materials/doorways.gdshaderinc"
void vertex() {
	wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	vec3 n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	// A dressed edge is narrower than one sample of a multisampled
	// pixel at grazing angles. Interpolate the constant block colour
	// separately from the recess and bound the latter in the fragment.
	if(abs(UV2.y+14.)<.25 && abs(UV2.x-4.)<.25) {
		vec3 axis=normalize(vec3(120.,0.,196.));
		float tilt=max(abs(n.y),max(abs(dot(axis,n)),abs(dot(n,vec3(-axis.z,0.,axis.x)))));
		float edge=tilt<.968?.67:1.;
		COLOR=vec4(COLOR.rgb/edge,edge);
	}

    vec2 h=vec2(0.36,0.52);
    sun_mask=cover(wp)*clamp(.882+.129*n.y+.086*dot(n.xz,h),.622,1.);
	id=UV2.x;
	straws=vec2(.0);
	if(abs(id-6.)<.5 && n.y>.21 && n.y<.824)straws=roof_coord(wp,n.xz);
	beam=radiance(wp);
    carve=UV2.y;
    world_normal=n;
}
// Look a few centimetres into the fitted joints. Both camera distance
// and angle ease the offset, avoiding a jump at the end of its range.
vec2 shoulder(vec2 address,vec2 delta,float k,vec2 gx,vec2 gy){
	int levels=stone_detail>1.5?10:6;
	float step_size=1./float(levels);
	float start=1.-textureGrad(relief,stone_panel(address,k),gx,gy).b;
	float fraction=0.;
	for(int i=0;i<10;i++){
		if(i>=levels)break;
		float t=float(i+1)*step_size;
		float diff=1.-textureGrad(relief,stone_panel(address+delta*t,k),gx,gy).b-t;
		if(diff<.0){
			fraction=t+step_size*diff/max(start-diff,.00001);
			break;
		}
		start=diff;
	}
	return address+delta*fraction;
}
void fragment(){
	line_of_sight=sunward(wp,-VERTEX.z,.51,beam);
	vec3 al=COLOR.rgb;
	if(abs(carve+14.)<.25 && abs(id-4.)<.25) al*=clamp(COLOR.a,.67,1.);
	float rough=0.96;
	float k=floor(id+0.5);
	if(carve>1.75 && k<5.5) al*=.56+.49*smoothstep(2.,3.51,carve);
	if(k>19.5 && k<20.5 && carve<-.5){
		// Shallow ribbons of clean water run in the stone gutters. The lip
		// is dry at the margins, except when a shower fills the channel.
		vec2 q=vec2(UV.x*.12,UV.y*.47);
		vec3 sand=texture(surfaces,vec3(q,20.)).rgb;
		vec3 trough=texture(cloud,wp.xz*.617).rgb;
		// The red vertex channel is the signed current. Two overlapping
		// phases bound texture stretch at a change of speed or direction.
		float flow=2.*COLOR.r-1.;
		float ft=game_time*.585+trough.g*.047;
		vec2 phases=fract(vec2(ft,ft+.5))-.5;
		float dissolve=abs(phases.x)*2.;
		vec2 upstream=vec2(.021,flow*(1.201+.201*rain));
		vec3 wave=mix(texture(cloud,q*1.74-phases.x*upstream).rgb,
		              texture(cloud,q*1.74-phases.y*upstream).rgb,dissolve);
		vec2 downstream=vec2(flow*(.571+.054*rain),.018);
		vec3 cut=mix(texture(cloud,q.yx*.85-phases.x*downstream).rgb,
		             texture(cloud,q.yx*.85-phases.y*downstream).rgb,dissolve);
		float edge=abs(UV.x-.5)+.044*(wave.x-.5)+.17*(trough.r-.5);
		float high=.36+rain*.144;
		float water=1.-smoothstep(high-.064,high+.034,edge);
		float ao=1.-.286*smoothstep(.28,.48,edge);
		// Carry small wave fronts with the local current. The film is
		// bounded by real stones, so a ring stops at the bank or cover.
		vec2 turn=vec2(0.);
		float froth=0.;
		if(rill_count>0){
			vec2 here=wp.xz;
			vec2 ux=dFdx(UV), uy=dFdy(UV);
			float winding=sign(ux.y*uy.x-uy.y*ux.x);
			vec2 downstream_dir=(dFdx(here)*uy.x-dFdy(here)*ux.x)*winding;
			downstream_dir/=max(.0000001,length(downstream_dir));
			for(int i=0;i<8;i++){
				if(i>=rill_count)break;
				vec4 spot=rill_steps[i];
				vec2 offset=here-spot.xy;
				if(dot(offset,offset)>.573)continue;
				float age=spot.z;
				offset-=downstream_dir*(.262*age*flow);
				float radius=length(offset);
				float delta=radius-(.031+.382*age-.089*age*age);
				float weight=(1.-age)*spot.w*(1.-smoothstep(.003,.052+.039*age,abs(delta)));
				turn+=offset/max(.019,radius)*sin(102.*delta)*.354*weight;
				froth+=weight*(.367*(1.-smoothstep(.002,.026,abs(delta)))+.274*(1.-smoothstep(.0,.286,age)));
			}
		}
		vec3 n=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3((wave.g-cut.x)*.418+turn.x,0.,(wave.x-cut.z)*.418+turn.y));
		float reflection=pow(1.-max(dot(n,VIEW),0.),3.);
		vec3 R=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,n);
		float light=pow(max(dot(R,sun),0.),90.);
		float gloss=reflection*(.314+.378*wave.b);
		al=mix(sand*.55,mix(sand*vec3(.584,.641,.679),vec3(.18,.264,.226),.44),water)*ao;
		al=mix(al,vec3(.71,.805,.803),clamp(froth*water,.0,.84));
		NORMAL=normalize(mix(NORMAL,n,water));
		EMISSION=water*(gloss*vec3(.491,.634,.751)+vec3(.63,.54,.317)*light*beam)*(.14+.86*daylight);
		rough=1.-water*.74;
	} else if(k>21.5 && k<22.5){
		// Wood coals in the monolithic brazier. The darker surfaces
		// keep their ash crust as the light moves through adjoining cracks.
		vec2 p=wp.xz+vec2(-.631,.723)*wp.y;
		vec2 q=wp.zy+vec2(-.513,.374)*wp.x;
		float y=smoothstep(.08,.59,abs(dot(normalize(world_normal),vec3(.631,1.,-.723))));
		vec4 seams=mix(texture(grit,q*.248),texture(grit,p*.248),y);
		vec3 chips=mix(texture(grit,p*.942).rgb,texture(grit,q*.943).rgb,.46);
		float flake=abs(seams.a-.502+.064*(chips.r-.504));
		float crack=1.-smoothstep(.04,.142,flake);
		float pulse=.953+.113*sin(6.695*game_time+wp.z*18.3+wp.x*9.5);
		float edge=.394+.782*smoothstep(.227,.684,seams.r);
		float charred=.50+.591*smoothstep(.287,.62,seams.b);
		float heat=clamp(1.24*al.r*(.217*charred+.275*edge+.422*crack+.155*chips.b),.0,1.);
		al=vec3(.067,.058,.054)*(.73+.61*chips.r+.614*seams.a)*edge;
		al+=vec3(.103,.091,.081)*smoothstep(.614,.827,seams.g)*chips.b;
		EMISSION=vec3(1.34,.172,.016)*pulse*heat*heat+vec3(.646,.321,.038)*heat*heat*heat*crack;
		NORMAL=normalize(NORMAL+.364*(chips-.5));
    } else if(abs(k-14.)<.45 && carve>.981) {
		vec3 dir=normalize(world_normal);
		vec3 norm=pow(abs(dir),vec3(4.));
		vec3 axis=norm/(norm.x+norm.y+norm.z+.00001);
		vec3 q=wp/5.9;
		q.y+=.021*sin(q.z*2.137+q.x*3.94);
		vec3 stone=texture(surfaces,vec3(q.zy,14.)).rgb*axis.x;
		stone+=texture(surfaces,vec3(q.xz,14.)).rgb*axis.y;
		stone+=texture(surfaces,vec3(q.xy,14.)).rgb*axis.z;
		vec3 variation=texture(cloud,(q.xz+q.y)*.184).xyz;
		vec3 split=texture(relief,vec3(vec2(q.x+.67*q.y,q.z+.34*q.y),14.)).rgb;
		float stain=smoothstep(.43,.697,variation.r*.72+variation.g*.34);
		al*=stone*mix(vec3(.964,.991,1.),vec3(.708,.701,.67),stain)*1.128;
		NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(split.x-.5,.0,split.y-.5)*.351);
		rough=.886;
	} else if(k>0.5){
		bool silver=abs(k-23.)<.49;
		bool metal=silver || abs(k-12.0)<0.49;
		vec3 tc=vec3(UV,silver ? 12. : (k>23.5 ? 22. : k));
		bool lining=k==4. && carve< -11.75 && carve> -13.25;
		if(lining) tc.xy=wp.xz*vec2(.385,.43)+vec2(.31,-.75)*COLOR.r;
		vec3 dx=dFdx(VERTEX), dy=dFdy(VERTEX);
		vec2 a=dFdx(UV), b=dFdy(UV);
		vec3 c=cross(dy,NORMAL), d=cross(NORMAL,dx);
		vec3 T=c*a.x+d*b.x;
		vec3 B=c*a.y+d*b.y;
		float power=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-18));
		vec3 n;
		if(k<2.5 || k>23.5) {
			vec2 gx=a*vec2(.9375,1.);
			vec2 gy=b*vec2(.9375,1.);
			vec2 addr=UV;
			float range=length(VERTEX);
			float proximity=1.-smoothstep(4.23,9.87+1.33*stone_detail,range);
			if(stone_detail>.5 && proximity>.01) {
				// Convert the viewing vector to UV per metre on this face.
				float facing=max(.0,dot(NORMAL,VIEW));
				float scale=k<1.5?.019:(k>23.5?.058:.048);
				float jacobian=dot(dx,c);
				vec2 ray=vec2(dot(VIEW,T),dot(VIEW,B))*sign(jacobian)/max(abs(jacobian),1.e-9);
				vec2 delta=-ray*proximity*scale*smoothstep(.04,.28,facing)/max(.372,facing);
				addr=shoulder(UV,clamp(delta,vec2(-.028),vec2(.028)),k,gx,gy);
			}
			vec3 panel=stone_panel(addr,k);
			// Explicit footprint for the colour. Inferring anisotropy
			// across an array-slice boundary can select a coarse mip
			// for a single 2x2 quad on Mesa. Sample the long axis here.
			float ddx2=dot(gx,gx), ddy2=dot(gy,gy);
			float wide=max(ddx2,ddy2), thin=min(ddx2,ddy2);
			if(stone_detail>.5 && wide>max(2.1*thin,.0000017) && wide<.009) {
				float lod=9.912+.5*log2(max(thin,wide*.266));
				vec3 offset=vec3((ddx2>ddy2?gx:gy)*.234,0.);
				vec3 left=textureLod(surfaces,panel-offset,lod).rgb;
				vec3 right=textureLod(surfaces,panel+offset,lod).rgb;
				al*=.5*(left+right);
			}else{
				float lod=9.852+.5*log2(max(.00000012,wide));
				al*=textureLod(surfaces,panel,lod).rgb;
			}
			n.xy=textureGrad(relief,panel,gx,gy).xy*2.-1.;
			n.z=sqrt(max(.021,1.-dot(n.xy,n.xy)));
			if(stone_detail>.5 && proximity>.01){
				vec2 scale=k<1.5?vec2(6.171,3.31):(k>23.5?vec2(5.542,4.782):vec2(8.93,5.878));
				vec3 brush=vec3(addr*scale,4.);
				vec3 granite=textureGrad(surfaces,brush,a*scale,b*scale).rgb;
				vec2 chips=textureGrad(relief,brush,a*scale,b*scale).rg;
				float grain=dot(granite-vec3(.62,.584,.529),vec3(.26,.57,.17));
				al*=1.+grain*proximity*.637;
				n.xy+=proximity*(chips-.5)*.388;
				n=normalize(n);
			}
			// Mineral wash on a selection of courtyard walls. It leaves
			// masonry beds legible through the coating, particularly at
			// the dusty foot and the edges of the cuts.
			if(carve< -31.5 && COLOR.a>.75 && COLOR.a<.962 && k<2.5) {
				int index0=clamp(int(floor(-carve-31.5)),0,4095);
				float level0=wp.y-texelFetch(portals,ivec2((index0%32)*4+1,index0/32),0).z;
				float walk0=dot(wp.xz,vec2(world_normal.z,-world_normal.x));
				vec2 plane0=vec2(walk0,level0);
				vec3 flecks=texture(cloud,plane0*.695).rgb;
				vec3 binder=texture(cloud,plane0*vec2(.091,.113)).rgb;
				vec3 grain0=texture(surfaces,vec3(plane0*vec2(.322,-.291),28.)).rgb;
				float brightness=dot(al,vec3(.271,.564,.165));
				float tooth=dot(grain0,vec3(.21,.54,.25));
				float soil=1.-smoothstep(.04,.664,level0+.143*(binder.r-.5));
				float grit0=.223*(flecks.g-.5)+.232*(binder.b-.5)+.147*(tooth-.5);
				float solid0=smoothstep(.047,.327,brightness+grit0+.06);
				vec3 lime=vec3(.763,.711,.593);
				float strength=.638;
				if(COLOR.a>.812 && COLOR.a<.89) {
					strength=.832;
					lime=vec3(.861,.798,.723);
				} else if(COLOR.a>.89) {
					lime=vec3(.725,.518,.341);
					strength=.733;
				}
				lime*=.913+.79*grit0+.371*(tooth-.41)+.91*(brightness-.319)-soil*.28;
				al=mix(al,lime,strength*solid0);
				n.xy*=1.-.511*solid0;
				n=normalize(n);
			}
			// Gray finish and black line reported under later whitewash.
			// Only the interior application in the paired rooms is marked.
			if(k==1. && carve< -31.5 && COLOR.a<.711){
				float walk=dot(wp.xz,vec2(-world_normal.z,world_normal.x));
				vec2 pigment=vec2(walk,-wp.y);
				vec3 speck=texture(cloud,pigment*.739).rgb;
				vec3 oil=texture(cloud,pigment*vec2(.157,.263)).rgb;
				float grit0=(speck.g-.52)*.194+.188*(oil.r-.5)+.101*n.y;
				float damp=1.-smoothstep(.04,.55,wp.y+9.08+.05*(oil.g-.51));
				float brightness=dot(al,vec3(.3,.55,.15));
				float mark=wp.y+9.075-1.996+.016*grit0+.007*(oil.g-.5);
				float spread=max(.003,.614*fwidth(mark));
				float band=1.-smoothstep(.083-spread,.083+spread,abs(mark));
				float worn=smoothstep(-.116,.016,grit0+.039);
				float cover0=smoothstep(.047,.192,brightness+grit0);
				vec3 dust=vec3(.621,.6,.562)*(1.+.93*grit0+.82*(brightness-.29)-damp*.126);
				al=mix(al,dust,.663*cover0);
				al*=mix(vec3(1.),vec3(.223,.215,.219),band*(.53+.47*worn));
				n.xy*=1.-.423*cover0;
				n=normalize(n);
			}
		} else if(abs(k-5.)<.36 && COLOR.a<.974) {
			vec3 brush=vec3(UV,28.);
			n=texture(relief,brush).rgb*2.-1.;
			vec3 surface=texture(surfaces,brush).rgb;
			if(stone_detail>.5){
				vec2 smear=vec2(.138*wp.y,.167*wp.z-.164*wp.x);
				vec3 daub=texture(surfaces,vec3(UV.yx*1.137+smear,28.)).rgb;
				surface=mix(surface,daub,.339);
			}
			al*=surface;
			// A slightly broken edge where the coat meets the stone.
			// Both sides share the exact UVs of the underlying material.
			float h=COLOR.a*7.25;
			vec3 stain=texture(cloud,wp.xz*.149+wp.y*.079).rgb;
			al*=.915+.179*stain.g;
			if(h<.581) {
				vec3 wall=vec3(UV*vec2(3.5/3.45,3.45/2.9),3.);
				vec3 stone=texture(surfaces,wall).rgb;
				vec3 dry=texture(relief,wall).rgb*2.-1.;
				vec3 specks=texture(cloud,(wp.xz+wp.y*.7)*.917).rgb;
				float margin=h-.178+.127*(stain.r-.5)+.057*(specks.g-.5)+.041*(n.y+.431*dry.y);
				float fleck=smoothstep(-.008,.014,margin);
				float crease=smoothstep(-.063,-.006,margin)*(1.-smoothstep(.002,.014,margin));
				float shoulder=smoothstep(-.008,.011,margin)*(1.-smoothstep(.013,.046,margin));
				float soil=1.-smoothstep(.033,.367,margin);
				al*=1.-.135*soil;
				al=mix(vec3(.936,.941,.927)*.97*stone,al,fleck)*(.966-.177*crease+.051*shoulder+.034*smoothstep(.22,.329,margin));
				n=normalize(mix(dry,n,fleck)+vec3(.057*n.x,-.451*shoulder,.0));
			}
		} else {
			vec3 surface=texture(surfaces,tc).rgb;
			if(k==6. && world_normal.y>.21 && world_normal.y<.824){
				float closeup=1.-smoothstep(5.7,14.8,length(VERTEX));
				if(closeup>.005)surface=straw_course(straws,surface,(.618+.351*smoothstep(.76,.964,UV.y))*closeup);
			}
			al*=surface;
			n=texture(relief,tc).xyz*2.-1.;
		}
		if(abs(k-6.)<.5) {
			n.xy*=.514;
			if(world_normal.y>.21 && world_normal.y<.824) {
				// Vary the local pitch and reduce the regularity of the joins.
				vec2 wave=vec2(wp.x*.431+.762*wp.z,wp.y*.675+.028*wp.x);
				vec3 mottling=texture(cloud,wp.xz*.045+wp.y*.037).rgb;
				vec2 warp=vec2(sin(1.39*wave.x+.76*wave.y),sin(.559*wave.x+1.072*wave.y));
				vec3 windrow=vec3(UV*vec2(.701,.923)+vec2(.394,.026)+warp*vec2(.0024,.0137)+(mottling.rg-.5)*vec2(.008,.047),23.);
				vec3 stalks=texture(surfaces,windrow).rgb;
				vec3 cut=texture(relief,windrow,.381).xyz*2.-1.;
				float wash=mottling.r;
				float near_roof=1.-smoothstep(5.7,14.8,length(VERTEX));
				float end_roof=smoothstep(.806,.955,UV.y)*near_roof;
				al*=mix(stalks*1.248*(.894+.229*wash),vec3(1.),.195*near_roof+.709*end_roof);
				n.xy+=.693*cut.xy;
				n.xy*=1.-.415*near_roof-.454*end_roof;
				n=normalize(n);
			}
		}
		if(lining){
			// A separate block on either side of the water. Carry the
			// distance to its four edges through the ground mesh cuts.
			bool lid=carve< -12.5;
			vec2 scale=vec2(lid?.576:.174,.906);
			vec2 rim=(.5-abs(UV-.5))*scale;
			vec2 grain=texture(grit,wp.xz*.823).rg-.5;
			vec2 h=rim+grain*vec2(.0048,.0067);
			float width=.012+.006*grain.x;
			vec2 wear=1.-smoothstep(vec2(.0),vec2(width),h);
			float joint=min(h.x,h.y);
			float edge=1.-smoothstep(.0003,.0087,joint);
			float fade=1.-smoothstep(3.,12.,length(VERTEX));
			vec2 slope=vec2(.76,-.76)*sign(UV-.5)*wear;
			n=normalize(n+vec3(fade*(slope+.172*grain),.0));
			al*=1.-.446*edge*fade;
			float soak=lid?.0:1.-smoothstep(-.016,.056+.033*rain,UV.x*.174+.012*grain.y);
			al*=mix(vec3(1.),vec3(.637,.699,.656),soak);
		}
		if(abs(carve+16.)<.21){
			if(k==4.){
				// Fresh limestone on the working face. A finer white
				// stipple survives along the broken arrises.
				float nearby=1.-smoothstep(3.6,14.3,length(VERTEX));
				vec2 location=UV*vec2(2.7,-2.5);
				vec4 pocks=texture(grit,location*.953);
				vec4 flecks=texture(grit,location.yx*3.17);
				float bed=smoothstep(.49,.68,location.y)*(1.-smoothstep(.88,1.09,location.y));
				float edge=1.-smoothstep(.45,.62,location.y);
				float broken=mix(pocks.b,flecks.a,.27+.69*edge);
				float mark=smoothstep(.526,.685,broken+.057*bed);
				float light=dot(al,vec3(.298,.569,.133));
				al=mix(al,vec3(1.012,1.,.979)*light,.256);
				al+=nearby*(.092*mark+.194*(flecks.r-.5))*vec3(1.,.954,.921);
				al*=1.+.084*bed;
				n.xy*=.681;
				n.xy+=nearby*(.484*(pocks.rg-.5)+.37*(flecks.gr-.5));
				n=normalize(n);
			}
			if(k==11.){
				// Unwrap once around each rope. A quarter metre spans
				// nine twists at full size. Filter at oblique angles.
				float phase=UV.x*3.-UV.y*9.;
				float detail=1.-smoothstep(.1,.58,fwidth(phase));
				float twist=cos(6.283185*phase);
				float groove=1.-smoothstep(-.95,-.134,twist);
				al*=1.-detail*.235*groove;
				n.xy=n.xy*.338+detail*vec2(.236,-.102)*sin(6.283185*phase);
				n=normalize(n);
			}
		}
		if(k==4. && carve< -13.5 && carve> -14.5){
			// Closely fitted ashlar on Intik'ijllu. Fine pecking survives
			// the final dressing. The broken grain of a raw block recedes.
			float detail=1.-smoothstep(4.3,14.7,length(VERTEX));
			vec3 matrix=vec3(.284,.276,.269)*COLOR.rgb*clamp(COLOR.a,.67,1.);
			vec4 tooth=texture(grit,UV*vec2(2.772,2.516));
			vec4 pore=texture(grit,vec2(UV.y*.976-UV.x*.241,UV.x*.976+UV.y*.241)*5.21);
			float fleck=.473*(tooth.a-.5)+.195*(pore.a-.497)+.212*(tooth.g-.5);
			float shade=dot(al,vec3(.281,.531,.188));
			al=mix(matrix,mix(al,vec3(shade),.694),.352+detail*.106);
			al*=1.+detail*fleck;
			n.xy=n.xy*.284+detail*((tooth.gr-.5)*.415+(pore.rg-.5)*.213);
			n=normalize(n);
		}
		if(k==4. && carve< -10.5 && carve> -11.5){
			// The diorite face at Hatunrumiyoq. Vary the dressing over
			// the broad planes. Two grain sizes soften into the distance.
			float peck=smoothstep(.337,.752,COLOR.a);
			float detail=1.-smoothstep(2.72,9.87,length(VERTEX));
			vec2 p=vec2(.973*UV.x+.231*UV.y,.973*UV.y-.231*UV.x);
			vec4 coarse=texture(grit,p*1.393);
			vec4 fine=texture(grit,UV.yx*3.219);
			float crystal=coarse.a*.64+fine.a*.36-.491;
			float light=dot(al,vec3(.273,.516,.211));
			float pore=clamp(crystal+.057*peck,.0,.35);
			vec3 plane=mix(al,light*vec3(1.02,.994,1.012),.492);
			al=plane*mix(vec3(1.),vec3(1.043,1.021,1.048),detail);
			al*=1.+detail*(.63*crystal+.28*(fine.b-.54)+.18*pore);
			n.xy=n.xy*(.384+.137*peck)+detail*((coarse.rg-.5)*(.381+.424*peck)+(fine.gr-.5)*.526);
			n=normalize(n);
		}
		if(k==8. && carve< -17.9 && carve> -19.1) {
			// Grain follows the sweep of each limb. Mottled layers of
			// bark and the pale patches at a fork cross the joint.
			float near_tree=1.-smoothstep(7.,21.,length(VERTEX));
			float join=clamp(-carve-18.,0.,1.);
			vec2 base=wp.xz+wp.y*vec2(.638,-.773);
			vec2 side=wp.xy+wp.z*vec2(-.741,.194);
			float up=smoothstep(.162,.88,abs(dot(vec3(-.638,1.,.773),normalize(world_normal))));
			vec4 drape=mix(texture(cloud,side*.33),texture(cloud,base*.33),up);
			vec4 salt=mix(texture(grit,side*.251),texture(grit,base*.251),up);
			vec4 fine=texture(grit,(side+base*.47)*1.293);
			float thread=dot(salt.xyz-.5,vec3(.723,.71,.257))+.381*(salt.a-.5);
			float chips=thread*.463+.335*(fine.a-.5)+.196*(fine.r-.5);
			vec3 tone=vec3(.163,.061,.028)*COLOR.rgb;
			al=mix(al,tone*(1.+thread),join*.88);
			n.xy*=1.-join*.853;
			float weather=(drape.b-.5)*.52+(drape.g-.49)*1.14+(drape.r-.5)*.31;
			float peeling=smoothstep(.047,.336,chips+.472*weather);
			float lichen=smoothstep(.271,.383,chips*.83+weather+.058*join+.074*world_normal.y);
			vec3 bark=mix(al*vec3(.797,.914,.947),al*vec3(1.138,1.214,1.147)+vec3(.109,.044,.02),peeling);
			vec3 pale=vec3(.291,.241,.164)*(1.+.817*thread);
			pale=mix(pale,vec3(.137,.143,.083),smoothstep(.375,.617,drape.g));
			bark=mix(bark,pale,.463*lichen);
			bark*=1.+thread*.385+(fine.r-.493)*.422+weather*.189;
			al=mix(al,bark,near_tree);
			n.xy+=near_tree*.762*(salt.gr-.5+fine.gr-.5);
			n=normalize(n);
		}
		if(metal){n.xy*=.32;}
		NORMAL=normalize(NORMAL*max(0.2,n.z)+power*(n.x*T-n.y*B));
		if(metal){
			if(silver) al=vec3(.92,.971,1.0)*(.798*al.r+.213*al.g);
			vec3 R=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,NORMAL);
			float e=pow(clamp(.39+.45*R.y+.16*R.x,0.,1.),1.15);
			float light=exp(-26.*abs(R.y-.086));
			float sunspot=pow(max(0.,dot(R,sun)),26.);
			METALLIC=.72;
			rough=.307;
			float level=.345+daylight*(.697-rain*.23);
			EMISSION=al*(.236+.485*e+(.215*light+.51*sunspot*beam)*vec3(1.,1.26,1.51))*level;
		}
		else if(k>20.5 && k<21.5){ rough=.436; }
		else if(k<5.0 || k>12.5){
			rough=0.8;
			if(k==4. && carve< -13.5 && carve> -14.5) rough=.697;
			if(lining && carve> -12.5) rough-=.25*(1.-smoothstep(.0,.29,UV.x));
			vec2 p=wp.xz+vec2(0.34,0.9)*wp.y;
			vec3 dirt=texture(cloud,p*0.045).rgb;
			al*=(0.86+dirt.x*0.18+dirt.y*0.10);
			if(k<4.5 || k>23.5){
				if(stone_detail>.5){
					al=deposits(al,wp,normalize(world_normal),carve,k,length(VERTEX),n,dirt,rough);
				}else if(carve< -2.25 && carve> -6.){
					float wet=1.-smoothstep(.01,.392,carve+4.+.218*(dirt.g-.5));
					al*=1.-vec3(.361,.331,.39)*wet;
				}
			}
		}
	}
	// Centimetre-size offerings and woven cloth at Huallatapampa.
	// Attenuate fine patterns at distance so they fade
	// before the threads begin to shimmer.
	if(k<.5 && carve<-17.5 && carve> -19.5) {
		vec2 mm=UV*1000.;
		vec4 fiber=texture(grit,UV*vec2(5.87,5.983));
		if(carve> -18.5){
			vec4 dye=texture(cloud,UV*vec2(3.37,2.82));
			vec2 warp=mm*vec2(.708,.826)+.614*(dye.rg-.5);
			vec2 attenuation=vec2(1.)-smoothstep(vec2(.302),vec2(.853),fwidth(warp));
			vec2 picks=vec2(cos(6.283185*warp.x),cos(6.283185*warp.y))*attenuation;
			float twill=cos(3.141593*(warp.x+warp.y))*.27+.43;
			float cord=mix(picks.x,picks.y,twill);
			float hair=(fiber.b-.48)*.42+(fiber.a-.5)*.33;
			al=al*vec3(.933,.897,.835)*(.968+.133*cord+hair+.336*(dye.g-.44));
			al+=vec3(.038,.033,.033)*(.485+fiber.g)*(.857+.463*cord);
			// The short-range shadow at the point of contact is finer
			// than one texel of the daylight shadow map.
			vec2 a=mm-vec2(-110.,.0);
			vec2 b=mm-vec2(110.,.0);
			vec2 c=mm-vec2(-36.,-4.);
			vec2 d=mm-vec2(34.765,-12.662);
			vec2 h=vec2(abs(.991*a.x+.134*a.y+1.546)-12.14,abs(.969*a.y-.134*a.x)-1.672);
			vec2 g=vec2(abs(.984*b.x-.176*b.y-1.38)-10.94,abs(.987*b.y+.176*b.x)-2.1);
			vec2 j=vec2(abs(.974*c.x+.229*c.y+.23)-7.779,c.y*.974-.229*c.x);
			vec2 l=vec2(abs(.977*d.x-.215*d.y)-4.118,.977*d.y+.215*d.x-1.1);
			float occlusion=1.-smoothstep(1.45,5.1,min(length(h),length(g)));
			occlusion=max(occlusion,1.-smoothstep(2.7,7.1,min(length(j),length(l))));
			al*=1.-.548*occlusion;
			NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3((fiber.g-.5)*.485+picks.y*.074,0.,(fiber.a-.43)*.437+picks.x*.078));
		} else {
			// Broad streaks of red and cream follow the growth lines
			// in shell. These contours continue over the carved edges.
			float u=mm.x*.381-mm.y*.477+sin(mm.y*.238+.1*mm.x)+.31*sin(mm.x*.673+mm.y*.314);
			float fade=1.-smoothstep(.52,2.48,fwidth(u));
			float curve=(sin(u*1.102)+.531*sin(.54*u+.22))*fade;
			float fine=.5+.5*cos(4.3*u+fiber.b*.976);
			float roll=1.-smoothstep(.19,.84,fwidth(u)*.693);
			float glow=smoothstep(.329,1.39,curve)*.63+.086*fine*roll;
			al=mix(al*vec3(1.058,.983,.972),vec3(1.,.914,.836),glow*.619);
			al*=.942+.121*curve+.163*fine*roll+.114*(fiber.b-.5)+.16*(fiber.g-.5);
			vec3 R=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,NORMAL);
			float gloss=pow(max(.0,dot(R,sun)),31.);
			EMISSION=al*(.124+.13*max(.0,R.y)+.335*gloss)*daylight;
			NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(fiber.r-.5,fiber.b-.5,fiber.g-.5)*.161);
			rough=.334+.133*fine*roll;
		}
	}
	gate_transmission=1.;
	if(carve< -31.5){
		float direct;
		float reflected;
		al=room_light(carve,al,wp,normalize(world_normal),k,direct,reflected);
		gate_transmission=direct;
		EMISSION=al*reflected*vec3(.931,.952,1.0);
	}
	float hemi=dot(normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz),normalize(vec3(.431,.89,.263)));
    ALBEDO=al*silhouette(wp)*sun_mask*(.918+.114*hemi)*(1.0-0.20*rain);
	ROUGHNESS=rough*(1.0-rain*0.51);
	SPECULAR=0.30;
}
