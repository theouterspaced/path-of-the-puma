shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://materials/shared.gdshaderinc"
#define ROOM_LIGHT
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/projection.gdshaderinc"

uniform sampler2DArray surfaces : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap,repeat_enable;
uniform sampler2D grit:filter_linear_mipmap,repeat_enable;
uniform sampler2D fleece:filter_linear_mipmap,repeat_enable;
uniform sampler2D tableware:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2DArray panels:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
uniform float stone_detail=1.;
uniform float daylight=1.;
uniform vec3 sun=vec3(.4,.5,.3);
varying vec3 wp;
varying vec3 face;
varying vec3 local;
varying vec3 across;
varying float sun_mask;
varying float id;
varying flat float room;
#include "res://materials/doorways.gdshaderinc"

float address(float value){
	if(value<.03125)return .0;
	float s=value>=.5?0.:(value>=.25?1.:(value>=.125?2.:3.));
	return -32.-(1024.*s+round(value*(2048.*exp2(s)))-1024.);
}

void vertex(){
	id=UV2.x;
	if(id>=49. && id<=52.){
		// Match the colours on either side of each piece. Use the full
		// range of patterned cloth on the frames at the Aqllawasi.
		ivec2 origin=ivec2(floor(MODEL_MATRIX[3].xz*4.));
		int style=((origin.x*5417+origin.y*677+origin.x*origin.y*7)&4095)>>2;
		int pick=(style+(id>51.5?1+((style/6)%5):0))%6;
		float where=address(abs(COLOR.a));
		if(id==49. && where< -31.5 && distance(MODEL_MATRIX[3].xz,vec2(190.,222.))<36.){
			pick=(int(-where-32.+.5)*5+1)%12;
		}
		if(id>=50. && where> -31.5){
			float fall=max(.0,1.813-VERTEX.y);
			float phase=1.81*game_time+float(style)*.683+VERTEX.x*3.6;
			float breeze=clamp(wind_rate,.34,1.68)*.0052;
			VERTEX.z+=breeze*fall*(.63*sin(.71*phase+1.87*fall)+.37*cos(phase+fall*2.11));
		}
		id+=float(pick)/32.;
	}
	if(id>=40. && id<=42.){
		ivec2 origin=ivec2(floor(MODEL_MATRIX[3].xz*4.));
		int style=(origin.x*6221+origin.y*1607+origin.x*origin.y*3)&4095;
		int choices=id==42.?6:4;
		id+=float((style>>4)%choices)*.0625;
	}
	if(id>=37. && id<37.25 && COLOR.a<-.007)id+=.25;
	if(id==38. && COLOR.a<-.007)id+=.375;
	if(abs(id-32.)<.25){
		ivec2 origin=ivec2(floor(MODEL_MATRIX[3].xz*4.));
		float seed=float((origin.x*3571+origin.y*8929+origin.x*origin.y*3)&127)/127.;
		id=32.+.375*seed;
		// V runs from under the shoulders to the foot and back up
		// over the body. Vary the length and angle of the return.
		float turn=smoothstep(1.965,3.156,UV.y);
		float leaning=fract(17.93*seed)-.5;
		VERTEX.z+=turn*((seed-.5)*.222+leaning*.379*VERTEX.x);
		VERTEX.x*=.981+.089*(fract(seed*19.3)-.5);
		VERTEX.y+=turn*(.0045*sin(4.7*VERTEX.x+seed*21.)+.004*sin(12.*VERTEX.x-4.*turn));
	}
	if(abs(id-31.)<.25){
		if(COLOR.a<-.007){
			VERTEX.y=.281;
			VERTEX.xz*=.947;
			NORMAL=vec3(.0,1.,.0);
		}else{
			id=30.;
		}
	}
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	local=VERTEX;
	across=NORMAL;
	face=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	sun_mask=cover(wp)*clamp(.882+.129*face.y+.086*dot(face.xz,vec2(.36,.52)),.622,1.);
	room=address(abs(COLOR.a));
	beam=radiance(wp);
}

void fragment(){
	vec3 al=COLOR.rgb;
	float rough=.859;
	float k=floor(id+.5);
	vec3 glow=vec3(.0);
	vec2 smear=vec2(dot(local.xz,vec2(.671,.761)),local.y);
	if(k==54. || k==55.){
		// Earlier vessels. Slip on the lower half of the tableware sheet.
		if(k==54.) al*=texture(tableware,UV).rgb;
		vec2 clay=local.xz+vec2(.431,.839)*local.y;
		vec4 wash=texture(grit,clay*4.68);
		vec4 dots=texture(grit,vec2(clay.x-clay.y,local.y)*7.19);
		float narrow=1.-smoothstep(.00085,.003,length(fwidth(clay)));
		float ridges=sin(local.y*1875.+3.51*dots.r+1.7*wash.g);
		al*=.846+.17*wash.b+.13*dots.r+.041*narrow*ridges;
		rough=.659-.165*wash.r-.06*dots.b;
	}else if(k>=49. && k<=52.){
		float motif=round((id-k)*32.);
		vec2 uv=clamp(UV,vec2(.0),vec2(1.));
		vec4 threads=texture(grit,UV*vec2(2.46,1.39));
		vec4 yarn=texture(grit,UV*.631);
		vec3 dyed=k==50.?vec3(.806,.589,.353):texture(panels,vec3(uv,motif)).rgb;
		// Match the number of warp ends along the upper edge to the
		// hanging cords. Filter the relief separately from the dye.
		vec2 fiber=UV*vec2(206.,328.);
		vec2 visible=1.-smoothstep(vec2(.17),vec2(.55),fwidth(fiber));
		vec2 ridges=cos(6.28318*fiber+threads.ga*.842)*visible;
		float curl=.078*ridges.x+.112*ridges.y+.031*ridges.x*ridges.y;
		float shade=.785+.253*threads.r+.187*yarn.g+curl;
		if(k>=50.)shade*=.941+.064*smoothstep(.04,.18,abs(local.y-1.813));
		al*=dyed*shade;
		NORMAL=normalize(NORMAL+.084*(threads.rgb-.5)+.041*vec3(ridges,.0));
		rough=.929;
	}else if(k==40. || k==41.){
		// Paired keros. Each vessel shares a pattern with its twin.
		// The cut catches the light on the side facing the sun.
		float motif=floor(.5+(id-k)*16.);
		vec3 wood=mix(vec3(.364,.213,.124),vec3(.558,.344,.189),fract(.53+motif*.643));
		vec2 line=UV*vec2(2.47,.311)+vec2(step(.0,local.x)*.343,motif*.142);
		vec4 fiber=texture(grit,line*.336);
		line.x+=.084*local.y+.042*fiber.b;
		vec3 fleck=texture(grit,line*vec2(2.11,1.3)).rgb;
		float visible=1.-smoothstep(.005,.015,length(fwidth(line)));
		float flecks=cos(line.x*273.+2.1*fleck.r+.475*fiber.g);
		float shade=.622+.362*fiber.g+.338*fleck.r+.156*fiber.a+.044*visible*flecks;
		al*=wood*shade;
		rough=.529-.194*fleck.g;
		if(k==40.){
			vec2 origin=vec2(mod(motif,2.)*1024.,floor(motif*.5)*352.);
			vec2 pos=origin+8.+vec2(UV.x+.25,UV.y)*vec2(1008.,336.);
			vec3 engraving=texture(tableware,pos/vec2(2048.)).rgb;
			al*=.125+.912*engraving.b;
			rough+=.441*(1.-engraving.b);
			vec3 n=normalize(across);
			vec3 t=normalize(vec3(-n.z,.0,n.x));
			vec3 b=cross(n,t);
			vec2 slant=engraving.xy*2.-1.;
			vec3 relief_n=n+.918*(t*slant.x+b*slant.y);
			NORMAL=normalize(mat3(VIEW_MATRIX)*mat3(MODEL_MATRIX)*relief_n);
		}else{
			rough+=.118;
		}
	}else if(k==42. || k==43. || k==44.){
		vec2 wash=local.xz+local.y*vec2(.51,.79);
		vec4 speckle=texture(grit,wash*3.67);
		vec4 slip=texture(grit,wash*1.583);
		if(k==42.){
			float deco=floor(.5+(id-k)*16.);
			vec2 tone=local.xz*(151./.0774)+vec2(224.+320.*deco,864.);
			vec3 pigment=texture(tableware,tone/vec2(2048.)).rgb;
			al*=pigment*(.958+.118*slip.g);
		}
		float rings=cos(1156.*length(local.xz)+slip.b*3.);
		float visible=1.-smoothstep(.001,.005,length(fwidth(wash)));
		al*=.734+.205*slip.r+.251*speckle.g+.029*rings*visible;
		rough=.643-.167*speckle.r;
	}else if(k==45.){
		vec3 p=local*vec3(8.91,9.42,8.66);
		vec2 sample_pos=vec2(p.x,p.z)+p.y*vec2(.396,.881);
		vec4 grain=texture(grit,sample_pos*1.58);
		vec4 dapple=texture(grit,UV*.357+sample_pos*.251);
		vec2 eyes=sample_pos*3.24;
		vec2 cell=floor(eyes);
		vec2 sub=fract(eyes)-.5;
		float seed=fract(52.982*fract(dot(cell,vec2(.0671,.005837))));
		sub+=.198*vec2(sin(21.*seed),cos(18.*seed));
		sub.x*=.77+.431*seed;
		float r=length(sub);
		float edge=max(.003,length(fwidth(eyes)));
		float pit=1.-smoothstep(.013-edge,.048+.6*edge,r);
		float eye=pit*step(.333,seed)*(1.-smoothstep(.084,.266,edge));
		float spot=smoothstep(.433,.687,dapple.g);
		al*=.633+.227*grain.g+.229*dapple.b;
		al=mix(al,al*vec3(1.15,.913,.914),spot);
		al*=1.-.607*eye;
		al+=vec3(.136,.076,.031)*eye*(19.*sub.y);
		al=mix(al,al*vec3(.951,.676,.575),.286*smoothstep(.57,.768,dapple.r+.307*grain.g));
		NORMAL=normalize(NORMAL+.033*(grain.rgb-.5)+eye*vec3(sub*6.,.0));
		rough=.68;
	}else if(k==33. || k==35. || k==36.){
		// Narrow fibres following the stalk. The joint of each stem
		// carries two darker rings and a ridge of paler material.
		vec4 vein=texture(grit,UV*vec2(.863,.063));
		vec4 wear=texture(grit,UV*vec2(.41,.23));
		float i=abs(fract(UV.y+vein.r*.012)-.5);
		float w=max(.002,min(.184,fwidth(UV.y)*.51));
		float node=1.-smoothstep(.008-w,.016+w,abs(i-.014));
		float ring=1.-smoothstep(.011-w,.022+w,i);
		float lit=1.-smoothstep(.006-w,.014+w,i);
		float sharp=1.-smoothstep(.031,.16,w);
		float shade=1.-sharp*(node*.19+.14*ring-.36*lit);
		al*=shade*(.817+.213*vein.g+.112*wear.a+.095*vein.r);
		al*=.817+.183*smoothstep(.0,.34,local.y);
		if(k==33.){
			float gap=min(min(abs(local.y-.165-.008*local.x),abs(local.y-.905+.017*local.x)),abs(local.y-1.726-.012*local.x));
			float seam=1.-smoothstep(.004,.064,gap);
			float fibre=.68+.32*abs(normalize(across).z);
			al*=fibre*(1.-.37*seam);
		}
		if(k==35.)al*=.879+.121*abs(normalize(across).z);
		if(k==36.){
			float plait=abs(fract(local.x/.194+.5)-.5);
			float press=1.-smoothstep(.016,.188,plait);
			al*=1.-.327*press*(1.-smoothstep(-.021,-.003,abs(local.z-.121*local.y+.113)-.031));
		}
		rough=.719-.107*wear.g;
	}else if(k==34.){
		vec3 cord=texture(grit,UV).rgb;
		float thread=.5+.5*cos(501.*(UV.x+.566*UV.y)+2.1*cord.b);
		al*=.783+.305*cord.r+.12*thread*(1.-smoothstep(.001,.007,length(fwidth(UV))));
		rough=.901;
	}else if(k==32.){
		float seed=clamp((id-32.)*(1./.375),.0,1.);
		float mark=fract(seed*7.63);
		// Camelid wool in natural colours, with occasional dyed stripes.
		vec3 linen=vec3(.892,.813,.676);
		vec3 umber=vec3(.472,.302,.184);
		vec3 dark=vec3(.183,.124,.108);
		vec3 red=vec3(.681,.154,.074);
		vec3 field=seed<.197?linen:(seed<.421?vec3(.678,.492,.307):(seed<.659?vec3(.522,.452,.394):(seed<.817?umber:vec3(.702,.263,.116))));
		vec3 stripe=mark<.21?red:(mark<.774?dark:vec3(.124,.224,.228));
		vec3 seam=seed<.422?umber:linen;
		vec2 pos=UV;
		float d=min(pos.x,1.-pos.x);
		float hem=min(pos.y,abs(3.66215-pos.y));
		float span=mix(.074,.163,fract(31.17*seed));
		float aa=max(.00025,fwidth(d))*.671;
		float border=1.-smoothstep(span-aa,span+aa,d);
		float pair=abs(d-span*1.263);
		float waist=abs(d-.448);
		float width=.0096+fract(seed*11.7)*.016;
		float thin=1.-smoothstep(width*.461-aa,width*.461+aa,pair);
		if(mark>.526)thin=max(thin,1.-smoothstep(width-aa,width+aa,waist));
		vec3 base=mix(field,stripe,clamp(border+thin,.0,1.));
		float braid=abs((mark<.368?d:abs(d-span*.49))-.025);
		float pin=1.-smoothstep(.006-aa,.006+aa,braid);
		float knots=1.-smoothstep(.004-aa,.004+aa,abs(d-.011));
		base=mix(base,seam,max(pin,knots));
		float end=1.-smoothstep(.012,.022,hem);
		base=mix(base,mark<.6?dark:red,end);
		// Slightly irregular naps break up the finer rows of yarn.
		vec4 fuzz=texture(fleece,pos*.927);
		vec4 nap=texture(grit,pos*3.78);
		vec3 wool=texture(surfaces,vec3(pos*2.17,10.)).rgb;
		vec2 weave=pos*vec2(186.,207.)+fuzz.xy*.264;
		vec2 nearby=vec2(1.)-smoothstep(vec2(.132),vec2(.688),fwidth(weave));
		vec2 knot=nearby*sin(weave*6.28318+nap.a*.783);
		float glancing=pow(clamp(1.-abs(dot(NORMAL,VIEW)),.0,1.),2.);
		al*=base*(.357+.339*wool+.407*fuzz.b+.315*nap.g+.107*(knot.x+knot.y));
		al+=.182*glancing*fuzz.b;
		rough=.98;
	}else if(k==31.){
		// Cooked grain. An opaque surface held just below the lip, with
		// fine ripples, a meniscus, and scattered bubbles at the edge.
		vec2 axis=local.xz;
		float r=length(axis);
		float time=game_time*.582+dot(floor(wp.xz*.031),vec2(5.3,2.8));
		vec2 swirl=axis*3.61+.029*sin(vec2(time,-time)+axis.yx*31.);
		vec4 oil=texture(grit,swirl*.438);
		vec4 meal=texture(grit,swirl*1.186+vec2(.134,.613));
		float grain=smoothstep(.45,.756,meal.g*.781+oil.b*.292);
		float rim=smoothstep(.112,.163,r+.009*(oil.b-.5));
		vec2 cells=axis*47.1;
		vec2 index=floor(cells);
		vec2 start=fract(cells)-.5;
		float seed=fract(52.982*fract(dot(index,vec2(.0671,.005837))));
		vec2 jitter=.327*vec2(sin(seed*16.343),cos(seed*8.821));
		float swell=fract(seed*13.7+time*(.743+seed*.661));
		float radial=length(start-jitter);
		float edge=.117*smoothstep(.1,.81,swell)+.057;
		float line=1.-smoothstep(.007,.047,abs(radial-edge));
		float live=(1.-smoothstep(.812,.977,swell))*smoothstep(.0,.096,swell);
		live*=step(.622-rim*.396,seed)*(1.-smoothstep(.21,.79,length(fwidth(cells))));
		float ripple=sin(51.*r+time*7.11+oil.g*6.3);
		al=mix(vec3(.326,.137,.042),vec3(.831,.54,.241),.234+grain*.288+oil.a*.337);
		al*=1.-.51*rim;
		al+=vec3(.29,.237,.179)*(line*live+rim*grain*.843);
		al*=.916+.07*ripple+.031*meal.r;
		rough=.347+.186*meal.g;
		vec3 bend=vec3(.033*ripple+.084*(oil.r-.5),1.,.085*(oil.g-.5));
		bend.xz+=vec2(start.x-jitter.x,start.y-jitter.y)*live*line;
		NORMAL=normalize(mat3(VIEW_MATRIX)*bend);
	}else if(k==5. || k==30.){
		// Fired clay. Keep the burnishing lines much finer than the
		// brush marks on the lime and earth of the houses.
		vec3 mottled=texture(surfaces,vec3(smear*.57,28.)).rgb;
		vec4 grain=texture(grit,smear*1.172);
		float ring=sin(431.*local.y+1.036*grain.r+3.55*mottled.r);
		al*=vec3(.85,.674,.531)+mottled*.184;
		al*=.889+.193*grain.a+.038*ring;
		rough=.674-.103*grain.g;
			if(k==30.){
			float soot=1.-smoothstep(.046,.213,local.y+.037*(grain.r-.312)+.06*(mottled.g-.47));
			al=mix(al,al*vec3(.28,.43,.54),soot);
			rough+=.211*soot;
		}
	}else if(k==25.){
		vec3 n=normalize(across);
		vec3 w=abs(n*n);
		w=w*w/max(dot(w,w),.001);
		vec3 tex=local*vec3(2.79,2.719,2.84);
		vec3 a=texture(fleece,tex.zy).rgb;
		vec3 b=texture(fleece,tex.xz).rgb;
		vec3 c=texture(fleece,tex.xy).rgb;
		vec3 curl=w.x*vec3(.0,a.g-.5,a.r-.5)+w.y*vec3(b.r-.5,.0,b.g-.5)+w.z*vec3(c.rg-.5,.0);
		float pattern=dot(w,vec3(a.b,b.b,c.b));
		float rim=pow(clamp(1.-abs(dot(VIEW,NORMAL)),.0,1.),2.);
		al*=.091+1.248*pattern+.324*rim;
		rough=.985;
		vec3 normal_local=normalize(n+curl*.957);
		NORMAL=normalize(mat3(VIEW_MATRIX)*mat3(MODEL_MATRIX)*normal_local);
	}else if(k==26.){
		// Broad rows, rounded kernels and a small depression at the germ.
		float aa=1.-smoothstep(.233,1.27,length(fwidth(UV)));
		vec2 g=fract(UV+vec2(.036,.021)*sin(UV.yx*6.2831))-.5;
		float seed=fract(52.982*fract(dot(floor(UV),vec2(.0671,.005837))));
		float dome=1.-smoothstep(.291,.558,length(g*g)*1.91);
		float p=length((g-vec2(.013,.139))*vec2(.995,1.25));
		float germ=smoothstep(.021,.171,p);
		al*=mix(.823,(.484+.494*dome+.162*seed)*(.832+.181*germ),aa);
		al*=vec3(.951,.946,.953);
		rough=.677;
	}else if(k==27.){
		vec4 dapple=texture(grit,smear*2.62);
		vec3 skin=texture(surfaces,vec3(smear*1.025,28.)).rgb;
		al*=.464+.347*dapple.a+.378*skin.rgb;
		rough=.812;
	}else if(k==28.){
		vec4 lint=texture(grit,UV*1.14);
		float t=UV.y+.19*sin(UV.x*12.566+UV.y*3.73);
		float aa=1.-smoothstep(.33,1.,fwidth(t)*31.);
		float cord=.5+.5*cos(6.283*31.*t+lint.a*.72);
		al*=(.791+.218*aa*(cord-.5)+.184*lint.g);
		rough=.92;
	}else if(k==29.){
		vec3 mixin=texture(surfaces,vec3(UV,5.)).rgb;
		al*=mixin*vec3(.668,.616,.566);
	}else if(k==37.){
		// The round seats and arched mouth have irregular dark rims.
		// Evaluate their soot per fragment so it cannot follow the
		// diagonal of a reduced mesh in oblique views of the stove.
		vec2 p=local.xz+vec2(.479,.826)*local.y;
		vec4 grain=texture(grit,p*1.215);
		vec4 wash=texture(grit,p*.432);
		vec3 tint=texture(surfaces,vec3(p*.914,5.)).rgb;
		int count=int(round(fract(id*4.)*4.));
		float seat=length(local.xz)-.168;
		float depth=.303;
		if(count==2){
			seat=min(length(local.xz+vec2(.204,.0))-.168,length(local.xz-vec2(.215,.0))-.139);
		}else if(count==3){
			seat=min(length(local.xz+vec2(.0,.124))-.168,length(vec2(abs(local.x)-.344,local.z-.106))-.136);
			depth=.407;
		}
		float lip=length(vec2(local.x,max(.0,local.y-.066)))-.116;
		float wear=.035*(grain.g-.47)+.057*(wash.b-.45);
		float hole=(1.-smoothstep(-.008,.091,seat+wear))*smoothstep(.103,.257,local.y);
		float mouth=(1.-smoothstep(.0,.117,lip+wear))*smoothstep(depth-.184,depth-.046,local.z);
		float soot=max(max(hole,mouth),UV.y);
		float mottling=.722+grain.g*.414+wash.r*.135;
		al*=mottling*(.71+tint*.471)*(.74+.26*smoothstep(.085,.266,local.y));
		al*=.53+.47*smoothstep(.0,.054,local.y);
		al*=mix(vec3(1.),vec3(.219,.198,.214),soot);
		al*=1.-.197*soot*grain.a;
		if(id>37.25){
			float pulse=.835+.097*sin(8.3*game_time+wp.z*4.73)+.072*cos(11.4*game_time+wp.x*9.);
			float hot=max(hole*(1.-smoothstep(.195,.255,local.y)),mouth*(1.-smoothstep(depth-.091,depth-.019,local.z)));
			hot=max(hot,UV.x);
			glow=vec3(1.,.161,.016)*hot*(.097+.157*grain.b)*pulse;
		}
		rough=.936-.062*wash.a;
	}else if(k==38.){
		vec4 fleck=texture(grit,(local.xz+local.y*vec2(.21,-.47))*2.429);
		vec3 branch=texture(surfaces,vec3(local.xz*vec2(3.46,1.43),8.)).rgb;
		float coal=smoothstep(.0,.711,UV.x);
		al=mix(branch*.977,vec3(.14,.082,.061)*(.726+fleck.r*.662),coal);
		float crust=smoothstep(.437,.633,fleck.a+.266*fleck.g)*coal;
		al+=vec3(.246,.231,.216)*crust;
		float stripes=.5+.5*cos((local.x+.027*local.z+.486*local.y)*792.+4.*fleck.g+3.*fleck.b);
		al*=.789+.21*stripes+.162*fleck.b;
		if(UV.x<-.22)al=vec3(.187,.144,.112)*(.524+fleck.g*1.31);
		if(id>38.25){
			float pulse=.879+.102*sin(7.56*game_time+wp.z*17.)+.067*sin(14.*game_time+wp.x);
			float split=1.-smoothstep(.005,.115,abs(fleck.g-.552));
			glow=vec3(1.,.121,.007)*pulse*coal*(.391+.418*fleck.a+.267*split)*(1.-.667*crust);
			glow+=vec3(.664,.344,.018)*split*coal*coal;
		}
		rough=.981;
	}else if(k==46. || k==48.){
		// Straw ends in the earthen walls of the fixed grain bins.
		// Use local metre spacing but sample a different part of the
		// wash on each bin. Fade out individual fibres as they shrink.
		vec2 panel=fract(MODEL_MATRIX[3].xz*vec2(.7041,.6317));
		vec2 q=UV+wp.xz*.071+panel*3.27;
		vec2 spread=q*vec2(.488,.502);
		vec3 plaster=texture(surfaces,vec3(spread,5.)).rgb;
		vec4 mottles=texture(grit,q*.515);
		vec4 sand=texture(grit,q*2.17);
		vec4 lumps=texture(grit,q*.14);
		float uneven=.774+.232*mottles.r+.143*sand.g+.173*lumps.a;
		vec3 wash=mix(vec3(.726,.512,.345),plaster,.73);
		vec2 straw=q*vec2(17.3,19.1)+.118*sand.rg;
		vec2 cell=floor(straw);
		vec2 grain=fract(straw)-.5;
		float seed=fract(52.982*fract(dot(cell,vec2(.0671,.005837))));
		vec2 slope=vec2(cos(seed*23.),sin(seed*23.));
		float half_span=.103+.208*fract(seed*19.7);
		float lateral=dot(grain,vec2(-slope.y,slope.x))-.093*(seed-.5);
		float along=dot(grain,slope)+.062*(seed-.5);
		float gap=max(abs(lateral),abs(along)-half_span);
		float aa=clamp(.45*length(fwidth(straw)),.004,.28);
		float cut=(.487+.638*fract(seed*63.47))*(1.-smoothstep(.021-aa,.028+aa,gap))*(1.-smoothstep(.048,.232,aa));
		float toe=.684+.342*smoothstep(.0,.39,local.y+.139*(mottles.r-.5));
		float seam=smoothstep(.416,.525,max(abs(local.x),abs(local.z)));
		float pressed=smoothstep(.357,.515,min(abs(local.x),abs(local.z)));
		al*=wash*uneven*toe*(1.-.064*seam*pressed);
		al=mix(al,al*vec3(1.19,1.11,.84)+vec3(.173,.126,.075),cut*.73);
		al*=1.-max(.0,2.7*(lateral-.023))*cut;
		if(k==48.)al*=vec3(1.212,.976,.751)*(.437+.877*mottles.a+.356*sand.b);
		NORMAL=normalize(NORMAL+.093*(sand.rgb-.5)+.141*(mottles.rgb-.5));
		rough=.923;
	}else if(k==47.){
		// An irregular surface of individual kernels. Use the two
		// closest centres for soft contact shadows, then let the
		// average colour take over as the detail becomes subpixel.
		vec2 q=UV*vec2(77.,89.)+MODEL_MATRIX[3].xz;
		vec4 germ=texture(grit,UV*3.49);
		float fade=1.-smoothstep(.29,1.07,length(fwidth(q)));
		q+=1.437*germ.xy;
		vec2 root=floor(q);
		vec2 near_vec=vec2(.0);
		float first=10.;
		float second=10.;
		float seed=.0;
		for(int i=-1;i<=1;++i){
			for(int j=-1;j<=1;++j){
				vec2 id0=vec2(float(i),float(j));
				vec2 spot=root+id0;
				vec3 roll=fract(vec3(spot.xyx)*vec3(.1031,.1030,.0973));
				roll+=dot(roll,roll.yzx+33.33);
				vec3 rnd=fract((roll.xxy+roll.yzz)*roll.zyx);
				vec2 v0=q-(spot+.091+.818*rnd.xy);
				float dd=dot(v0,v0);
				if(dd<first){
					second=first;
					first=dd;
					near_vec=v0;
					seed=rnd.z;
				}else{
					second=min(second,dd);
				}
			}
		}
		float seam=(sqrt(second)-sqrt(first));
		float shade=smoothstep(.0,.217,seam)*(.952-.446*first);
		vec3 maize=mix(vec3(.935,.636,.308),vec3(1.,.874,.626),seed);
		maize=mix(maize,vec3(.689,.292,.113),smoothstep(.921,.996,seed));
		al*=mix(vec3(.826,.619,.382),maize*(.583+.677*shade+.314*near_vec.y),fade);
		al*=.798+.382*germ.a;
		NORMAL=normalize(NORMAL+.235*(germ.rgb-.5)+.487*fade*vec3(near_vec,.0));
		rough=.739;
	}else if(k==22.){
		// Radiant seams in coals under a cooler crust. The open ends
		// of the logs darken outside the centre of the fire.
		vec2 chip=local.xz+local.y*vec2(.76,-.67);
		vec4 grain=texture(grit,chip*.774);
		float d=length(local.xz);
		float charge=(1.-smoothstep(.094,.364,d));
		float pulse=.943+.077*sin(8.3*game_time+41.*d+wp.x*4.73);
		float crack=1.-smoothstep(.019,.128,abs(grain.a-.521));
		float hot=charge*(.217+.248*grain.r+.319*crack);
		al=mix(vec3(.092,.061,.041),vec3(.258,.156,.082),grain.g);
		glow=vec3(1.,.218,.017)*pow(hot,1.463)*1.128*pulse;
		glow+=vec3(.471,.381,.016)*charge*crack*.187;
	}else if(k>.5){
		vec3 tc=vec3(UV,k);
		vec3 source=texture(surfaces,tc).rgb;
		al*=source;
		if(k==21.)rough=.476;
		// Relief on the basketry, stone, painted slip and wood.
		if(k!=10. && stone_detail>.5){
			vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);
			vec2 a=dFdx(UV), b=dFdy(UV);
			vec3 c=cross(dy,NORMAL), d=cross(NORMAL,dx);
			vec3 T=c*a.x+d*b.x;
			vec3 B=c*a.y+d*b.y;
			float power=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-18));
			vec3 n=texture(relief,tc).rgb*2.-1.;
			NORMAL=normalize(NORMAL*max(.31,n.z)+power*.688*(n.x*T-n.y*B));
		}
	}
	gate_transmission=1.;
	if(room< -31.5){
		float direct;
		float reflected;
		al=room_light(room,al,wp,normalize(face),.0,direct,reflected);
		gate_transmission=direct;
		glow+=al*reflected*.926*vec3(.931,.952,1.);
	}
	float hemi=dot(normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz),normalize(vec3(.431,.89,.263)));
	ALBEDO=al*silhouette(wp)*sun_mask*(.924+.106*hemi)*(1.-.147*rain);
	EMISSION=glow;
	ROUGHNESS=rough*(1.-.38*rain);
	SPECULAR=.277;
}
