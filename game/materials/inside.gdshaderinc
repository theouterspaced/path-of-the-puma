#include "res://materials/aperture.gdshaderinc"
uniform int hall_count=0;
uniform vec4 hall_location[2];
uniform vec4 hall_extent[2];
uniform vec4 hall_entry[2];
uniform vec4 hall_beam[2];
uniform vec3 key_light=vec3(.0,1.,.0);
uniform bool direct_aperture=false;
varying vec4 incoming;
varying vec2 interior;

// Outward light from the doorway and warm return from the dry floor.
// Slots follow tools/architecture.py, shared with the room surfaces.
vec4 within_hall(int idx,vec3 p,vec3 normal0,out float pass0,out vec2 factor){
	factor=vec2(.0,1.);
	pass0=1.;
	vec4 loc=hall_location[idx];
	vec4 span=hall_extent[idx];
	vec4 holes=hall_entry[idx];
	vec4 head=hall_beam[idx];
	vec2 front=vec2(-loc.w,loc.z);
	vec2 v=p.xz-loc.xy;
	vec3 site=vec3(dot(v,loc.zw),span.y*.5-dot(v,front),p.y-span.z);
	float side=min(span.x*.5-abs(site.x),span.y-site.y);
	float inside=smoothstep(-.132,holes.x+.362,site.y)*smoothstep(.0,.373,side);
	inside*=smoothstep(-.221,.0,site.z)*(1.-smoothstep(span.w-.07,span.w+.423,site.z));
	if(inside<=.0)return vec4(.0,.0,.0,1.);
	vec3 to_light=vec3(dot(key_light.xz,loc.zw),dot(key_light.xz,front),key_light.y);
	vec3 n=vec3(dot(normal0.xz,loc.zw),dot(normal0.xz,front),normal0.y);
	site.y=max(.02,site.y);
	if(direct_aperture)pass0=mix(1.,transmission(site,to_light,holes,head,span,loc),inside);
	float middle=.5*(holes.y-1.);
	float closest=clamp(round(site.x/holes.z+middle),.0,holes.y-1.);
	float sky=.0;
	float indirect=.0;
	float solid=holes.w*head.x*.864;
	for(int j=-1;j<=1;j++){
		float k=closest+float(j);
		if(k<.0||k>=holes.y)continue;
		float dx=(k-middle)*holes.z-site.x;
		vec3 delta=vec3(dx,site.y,.56*head.x-site.z);
		float d2=dot(delta,delta);
		float visible=1.-smoothstep(.88,1.56,abs(dx)/holes.z);
		float oblique=site.y*inversesqrt(.168*solid+site.y*site.y+dx*dx);
		float projected=solid/(d2+.44*solid);
		float incidence=dot(n,delta)*inversesqrt(d2);
		float facing=max(.0,incidence+.092);
		sky+=visible*projected*oblique*facing;
		indirect+=visible*projected;
	}
	float window=sqrt(max(.0,sky/(.846+1.149*sky)));
	float earth=.5-.5*n.z;
	float sunlit=max(.0,to_light.y)*beam*(1.-rain);
	float power=(.124+.876*daylight)*(1.-.204*rain);
	vec3 open_air=mix(vec3(.949,.948,.965),vec3(1.,.915,.804),sunlit);
	vec3 reflected=window*open_air*1.072;
	reflected+=vec3(1.,.765,.528)*earth*(.048+.079*min(1.,indirect));
	float fill=.773+.174*n.z+.148*min(1.,sqrt(max(.0,indirect)));
	factor=vec2(inside,mix(1.,clamp(.138+.526*window+.29*indirect,.0,1.),inside));
	return vec4(reflected*inside*power,mix(1.,fill,inside));
}
