shader_type sky;
uniform sampler2D field: repeat_enable,filter_linear_mipmap;
uniform vec3 top_color : source_color=vec3(0.08,0.27,0.48);
uniform vec3 middle_color : source_color=vec3(.41,.655,.835);
uniform vec3 horizon_color : source_color=vec3(.94,.85,.71);
uniform vec3 sun_tint : source_color=vec3(1.,.884,.679);
uniform vec3 cloud_light : source_color=vec3(1.,.96,.84);
uniform vec3 cloud_dark : source_color=vec3(.376,.469,.557);
uniform float coverage=0.;
uniform float day=1.;
uniform vec3 sun=vec3(.62,.61,-.25);
uniform float time_of_sky=0.;
uniform float night=0.;
uniform vec3 moon=vec3(0.,1.,0.);
uniform float meridian;
uniform vec4 shadow_axis=vec4(.0);
uniform float penumbra=.0;
uniform float moon_flux=1.;
uniform sampler2D stars: repeat_enable,filter_linear_mipmap;

uniform sampler2D lunar: repeat_disable,filter_linear_mipmap;
uniform mat3 libration;
uniform vec2 apparent=vec2(.00465,.0045);
uniform vec4 planets[5];

// Unit surface normal in the Moon's body-fixed coordinates. The prime
// meridian runs through the centre column of the LROC WAC mosaic.
vec3 moonlight(vec3 dir,float mu,float pixel) {
	float r=apparent.y;
	vec3 tangent=(mu*dir-moon)/r;
	float distance2=dot(tangent,tangent);
	float limb=1.-smoothstep(r-.53*pixel,r+.53*pixel,length(dir-moon));
	vec3 n=normalize(tangent-dir*sqrt(max(.0,1.-distance2)));
	vec3 local=n*libration;
	vec2 uv=vec2(.5+atan(local.y,local.x)/(2.*PI),.5-asin(clamp(local.z,-1.,1.))/PI);
	float lod=log2(max(1.,pixel*233./r));
	vec3 albedo=textureLod(lunar,uv,lod).rgb;
	float light=dot(n,sun);
	float earthshine=.119*(1.-day);
	float ratio=(earthshine+(1.-earthshine)*smoothstep(-.046,.079,light))*(.71+.29*sqrt(max(.0,light)));
	vec3 body=max(vec3(.0),albedo*1.61-.203)*ratio;
	vec3 tint=mix(vec3(1.,.732,.457),vec3(.949,.98,1.),smoothstep(.04,.37,dir.y));
	if(penumbra>.0){
		// Compare a point on the lunar disc with the projected axis
		// in lunar radii. The penumbra has finite width because the
		// source illuminating the Moon is a disc, not a point.
		float d=distance(tangent,shadow_axis.xyz);
		float t=smoothstep(shadow_axis.w,penumbra,d);
		float rim=clamp(d/max(.0001,shadow_axis.w),.0,1.);
		// Short blue wavelengths scatter out of the refracted beam.
		// The visible crescent of the photosphere is much brighter
		// as soon as a patch of the lunar face leaves the umbra.
		vec3 ember=mix(vec3(.231,.045,.024),vec3(.797,.274,.094),pow(rim,1.68));
		ember=mix(ember,vec3(.908,.473,.234),smoothstep(.81,1.,rim));
		ember*=1.-.814*smoothstep(.001,.124,moon_flux);
		float light0=pow(max(.0,t),.331);
		vec3 illum=vec3(1.)*(.823+.177*light0);
		body*=mix(ember,illum,smoothstep(.0,.369,light0)*(.576+.424*light0));
	}
	return body*tint*limb;
}
vec3 point_source(vec3 dir,vec4 axis,vec3 tint,float px){
	vec3 q=(dir-axis.xyz)/max(.00094,.575*px);
	float r2=dot(q,q);
	return tint*(exp(-r2)*(.556*axis.w)+.074*axis.w*exp(-r2*.265));
}
vec3 celestial(vec3 dir,float pixel) {
	float pole=dot(dir,vec3(.0,-.233726,-.972303));
	float hour=atan(dir.x,dot(dir,vec3(.0,.972303,-.233726)));
	vec2 eq=vec2((meridian+hour)/(2.*PI),asin(clamp(pole,-1.,1.))/PI+.5);
	float m=clamp(dot(dir,moon),.0,1.);
	float glare=pow(m,24.)*moon_flux;
	vec3 st=textureLod(stars,eq,clamp(log2(pixel*483.),.0,1.64)).rgb;
	vec3 colour=st*.679+st*st*.754;
	colour+=point_source(dir,planets[0],vec3(1.,.93,.839),pixel);
	colour+=point_source(dir,planets[1],vec3(1.,.981,.92),pixel);
	colour+=point_source(dir,planets[2],vec3(1.,.598,.363),pixel);
	colour+=point_source(dir,planets[3],vec3(1.,.91,.784),pixel);
	colour+=point_source(dir,planets[4],vec3(1.,.858,.713),pixel);
	colour*=1.-glare*.935;
	float radial=length(dir-moon);
	colour+=vec3(.648,.816,1.)*(.014*glare+moon_flux*(.052*pow(m,249.)+.098*pow(m,2403.)+.058*exp(-radial*131.)));
	colour*=smoothstep(apparent.y-.53*pixel,apparent.y+.53*pixel,radial);
	return colour*smoothstep(.01,.16,dir.y);
}
uniform sampler3D vapour : filter_linear,repeat_enable;
uniform int samples = 10;
#include "res://materials/overhead.gdshaderinc"

#include "res://materials/air.gdshaderinc"
float boundary(float h) {
 return .233*h*h+.275*smoothstep(.694,1.042,h)+.289*(1.-smoothstep(.002,.166,h));
}
float tuft(vec2 uv,float y,float flow) {
 vec3 p=vec3(uv*5.411,y*.498)+vec3(.039*y-flow*.219,.013*y+.054*flow,.172+.325*flow);
 float v=textureLod(vapour,p,.0).r;
 if(samples<7)return v;
 float small=textureLod(vapour,p.zxy*3.384+flow*vec3(.067,.427,-.145),.0).r;
 return v+(small-.51)*.337;
}
float density(vec2 uv,float h,float flow,float cut,float filter0) {
 vec4 humidity=textureLod(field,uv+vec2(.004,-.007)*h,max(filter0,1.62));
 float mass=sky_mass(humidity);
 return mass-cut-boundary(h)+.31*(tuft(uv,h,flow)-.494);
}

vec3 air_mass(vec3 bg,vec3 dir,vec3 position,float pixel) {
 float h=max(.0,dir.y);
 // At a grazing angle the ray crosses kilometres of air before
 // entering the lower deck. Its footprint grows in both dimensions.
 float span=inversesqrt(h*h+.032*.032);
 float layer=smoothstep(.046,.296,h);
 float reach=exp(-.168*max(.0,span-1.81));
 vec3 source=mix(moon,sun,smoothstep(-.18,-.008,sun.y));
 float scattering=clamp(dot(dir,source),.0,1.);
 float flare=.126*pow(scattering,7.)+.29*pow(scattering,65.);
 float flow=time_of_sky*.000486;
 vec2 origin=sky_origin(position.xz,flow);
 float cut=cloud_threshold(coverage);
 float floor0=base_height(position.y,coverage);
 float height=thickness_of_cloud(coverage);
 vec2 ray=dir.xz*span;
 vec2 step0=height*ray;
 float lod=clamp(log2(max(.5,pixel*1024.*floor0*span*sqrt(span))),.0,4.65);
 vec2 peak=origin+ray*floor0;
 float edge=smoothstep(.046,.239,h);
 // Wind-stretched ice above the lower decks.
 vec2 cir=position.xz*SKY_SCALE+ray*.293+vec2(-flow*.72,.186+flow*.113);
 vec4 w=textureLod(field,cir*.71,lod);
 vec4 thin=textureLod(field,cir*vec2(1.476,3.063)+w.ag*.142,lod);
 float trail=smoothstep(.509,.819,.527*thin.r+.209*thin.g+.264*w.a);
 bg=mix(bg,cloud_light,(.14*trail+.044*smoothstep(.513,.801,w.b))*(1.-coverage*.779)*edge);

 if(cut>=1.04)return bg;
 float glow=clamp(day+.242*night*moon_flux,.0,1.);
 float sunset=colour_window(sun.y)*(1.-smoothstep(.479,1.,coverage));
 float dusk=sunset*(1.-smoothstep(-.117,.061,sun.y));
 float angle=dot(dir,sun);
 float front_lit=smoothstep(-.496,.94,angle);
 vec3 ambient=mix(cloud_dark,vec3(.094,.14,.23),dusk*.854);
 ambient+=vec3(.048,.072,.112)*(1.-front_lit)*sunset;
 vec3 diffuse=mix(cloud_light,mix(vec3(.222,.292,.451),vec3(.865,.438,.388),front_lit),dusk*.875);
 vec3 front=diffuse+sun_tint*glow*flare;
 vec3 sky=vec3(.0);
 float trans=1.;
 if(samples==0){
  vec2 uv=peak+step0*.25;
  vec4 a=textureLod(field,uv,lod);
  float v=sky_mass(a)-cut;
  float shape=.08*(textureLod(field,uv*6.976,lod+1.).g-.5);
  float alpha=smoothstep(-.085,.082,v+shape);
  float shade=clamp(.85-.511*alpha+.239*a.g,.08,.99);
  sky=mix(ambient,front,shade)*alpha;
  trans=1.-alpha;
 }else{
  float unit=1./float(samples);
  // Space taps on concentric rings instead of parallel horizontal
  // slices. Rays at different elevations share the same air columns.
  float rel=height/floor0;
  float log_step=log2(1.+rel)*unit;
  float begin=log2(span*sqrt(max(.002,1.-.323*h*h)))/log_step;
  float scale=exp2((ceil(begin)-begin)*log_step);
  float growth=exp2(log_step);
  float stride=span*(growth-1.)/rel;
  vec2 shear=source.xz*height;
  for(int idx=0;idx<samples;idx++){
   float frac=(scale-1.)/rel;
   float path=scale*stride;
   vec2 uv=origin+ray*floor0*scale;
   scale*=growth;
   float den=density(uv,frac,flow,cut,lod);
   float opacity=smoothstep(-.024,.175,den)*smoothstep(.0,.132,frac)*(1.-smoothstep(.773,1.,frac));
   if(opacity<.001)continue;
   float part=1.-exp2(-16.151*opacity*path);
   vec2 q=uv+shear*.185;
   float level=frac+source.y*.185;
   float body=sky_mass(textureLod(field,q+vec2(.004,-.007)*level,lod+2.66))-cut-boundary(level);
   if(samples>=8){
    body+=.21*(textureLod(vapour,vec3(q*5.411,level*.498)+vec3(.039*level-flow*.219,.013*level+.054*flow,.172+.325*flow),.0).r-.5);
   }
   float dim=max(.0,body+.026);
   float direct=exp2(-dim*14.68);
   float edge0=1.-smoothstep(.01,.124,den);
   float fill=.124+.697*frac;
   float bright=clamp(fill+direct*.55+.137*edge0,.137,1.);
   vec3 light=mix(ambient,front,bright);
   light+=sun_tint*glow*(direct*.052+flare*.749*edge0);
   sky+=part*trans*light;
   trans*=1.-part;
   if(trans<.009)break;
  }
 }
 // Blend the distant billows into the local colour of the sky.
 // Preserve the solar aureole behind very fine cloud.
 vec3 scatter=mix(.57*horizon_color+.43*middle_color,bg,.614+sunset*.354);
 float distance_shade=clamp((1.-reach)*.632+.208*(1.-layer),0.,1.);
 sky=mix(sky,scatter*(1.-trans),distance_shade);
 vec3 combined=sky+trans*bg;
 return mix(bg,combined,smoothstep(.043,.206,h));
}

void sky() {
	vec3 dir=EYEDIR;
	float pixel=max(.000021,max(length(dFdx(dir)),length(dFdy(dir))));
	float h=max(dir.y,0.);
	float mu=clamp(dot(dir,sun),0.,1.);
	vec3 c=air_colour(dir,sun,coverage,horizon_color,middle_color,top_color);
	c+=sun_tint*(.13*pow(mu,5.)+.17*pow(mu,18.)+.27*pow(mu,95.)+.65*pow(mu,876.))*day;
	float disc=(1.-smoothstep(apparent.x-.519*pixel,apparent.x+.519*pixel,length(dir-sun)))*day;
	c+=vec3(1.28,1.14,1.24)*sun_tint*disc;
	if(night>.01 && h>.0){
		c+=night*celestial(dir,pixel);
	}
	if(h>.0 && length(dir-moon)<apparent.y+.56*pixel){
		float vis=smoothstep(.005,.146,h)*(1.-day*.572);
		c+=vis*moonlight(dir,clamp(dot(dir,moon),.0,1.),pixel);
	}
	if(dir.y>.023 && !AT_CUBEMAP_PASS)c=air_mass(c,dir,POSITION,pixel);
	COLOR=c;
}
