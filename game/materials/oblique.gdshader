shader_type spatial;
render_mode unshaded,depth_draw_never,depth_test_disabled,shadows_disabled,cull_disabled,fog_disabled;
uniform sampler2D surface_depth:hint_depth_texture,filter_nearest,repeat_disable;
uniform int pairs=10;
uniform float reach=.858;
uniform float intensity=.793;
void vertex(){
	POSITION=vec4(VERTEX.xy,1.,1.);
}
float depth_at(vec2 uv,vec4 projection){
	float z=textureLod(surface_depth,uv,0.).x*2.-1.;
	return -(projection.x*z+projection.y)/(projection.z*z+projection.w);
}
vec3 offset_at(vec2 uv,vec3 ray,float depth,vec2 step_uv,vec2 focal,vec2 offset,vec4 projection){
	float z=depth_at(uv+step_uv*offset,projection);
	return ray*(z-depth)+vec3(z*focal*offset,.0);
}
// Estimate the solid angle hidden by the nearest visible surfaces.
// All lengths are metres in eye space. Sample opposite points on
// a double spiral so part of each pair is near the contact.
float screen_shade(vec2 uv,vec2 pixel,vec2 scale,vec4 projection,float z){
	if(z>143.)return .0;
	vec2 focal=scale*pixel*2.;
	vec3 ray=vec3((uv*2.-1.)*scale,-1.);
	vec3 x1=offset_at(uv,ray,z,pixel,focal,vec2(1.,0.),projection);
	vec3 x2=-offset_at(uv,ray,z,pixel,focal,vec2(-1.,0.),projection);
	vec3 y1=offset_at(uv,ray,z,pixel,focal,vec2(.0,1.),projection);
	vec3 y2=-offset_at(uv,ray,z,pixel,focal,vec2(.0,-1.),projection);
	// A centred derivative suppresses the false creases that appear
	// over smoothly shaded curves. Keep it to one side at an edge.
	float size=max(1.5e-6,abs(focal.x)*z);
	vec3 a=dot(x1,x1)<dot(x2,x2)?x1:x2;
	vec3 b=dot(y1,y1)<dot(y2,y2)?y1:y2;
	vec2 bend=abs(vec2(x1.z-x2.z,y1.z-y2.z));
	vec2 centred=1.-smoothstep(vec2(.21),vec2(1.17),bend/size);
	a=mix(a,.5*(x1+x2),centred.x);
	b=mix(b,.5*(y1+y2),centred.y);
	// At high magnification, compare two slopes over a slightly
	// longer baseline. Fade back to nearest neighbours wherever the
	// samples would step off the surface or across a sharp corner.
	if(size<.0078){
		vec2 dx=vec2(4.,.0);
		vec2 dy=vec2(.0,4.);
		vec3 xx1=offset_at(uv,ray,z,pixel,focal,dx,projection);
		vec3 xx2=-offset_at(uv,ray,z,pixel,focal,-dx,projection);
		vec3 yy1=offset_at(uv,ray,z,pixel,focal,dy,projection);
		vec3 yy2=-offset_at(uv,ray,z,pixel,focal,-dy,projection);
		vec2 curve=abs(vec2(xx1.z-xx2.z,yy1.z-yy2.z))*.25;
		vec2 trust=1.-smoothstep(vec2(.51),vec2(2.34),curve/size);
		trust*=1.-smoothstep(.0016,.0078,size);
		vec3 x0=dot(xx1,xx1)<dot(xx2,xx2)?xx1:xx2;
		vec3 y0=dot(yy1,yy1)<dot(yy2,yy2)?yy1:yy2;
		vec2 err=abs(vec2(x0.z,y0.z)*.25-vec2(a.z,b.z));
		vec2 side=(1.-smoothstep(vec2(.15),vec2(.83),err/size))*(1.-smoothstep(.0016,.0078,size));
		a=mix(a,.25*x0,side.x);
		b=mix(b,.25*y0,side.y);
		a=mix(a,.125*(xx1+xx2),trust.x);
		b=mix(b,.125*(yy1+yy2),trust.y);
	}
	// A reflected projection flips the orientation of the cross
	// product. Always point the inferred surface into the room.
	vec3 n=cross(a,b);
	n*=inversesqrt(max(1.e-23,dot(n,n)));
	if(dot(n,ray)>.0)n=-n;
	float span=min(72.,reach/max(abs(focal.x*z),.000001));
	vec2 h=floor(uv/pixel)+.5;
	float d=fract(52.982*fract(dot(h,vec2(.06711056,.00583715))));
	float ang=(d-.5)*1.918+.526;
	vec2 r=vec2(cos(ang),sin(ang));
	float accum=.0;
	float scale0=1./float(pairs);
	for(int i=0;i<16;i++){
		if(i>=pairs)break;
		float k=(float(i)+.35+.644*d)*scale0;
		float radius=1.13+span*k*(.47+.53*k);
		vec2 offset=round(r*radius);
		for(int j=0;j<2;j++){
			vec2 at=abs(uv+offset*pixel-.5);
			float available=1.-smoothstep(.477,.5,max(at.x,at.y));
			vec3 delta=offset_at(uv,ray,z,pixel,focal,offset,projection);
			float sq=dot(delta,delta);
			float angle=dot(n,delta)*inversesqrt(max(.0000001,sq));
			float f=max(.0,1.-sq/(reach*reach));
			f*=.576+.424*f;
			float sample0=max(.0,angle-.074)*f;
			accum+=sample0*available;
			offset=-offset;
		}
		r=vec2(.36237489*r.x-.93203242*r.y,.93203242*r.x+.36237489*r.y);
	}
	return min(.385,accum*scale0*intensity*0.816)*(1.-smoothstep(51.,134.,z));
}
void fragment(){
	mat4 inv=INV_PROJECTION_MATRIX;
	vec4 p=vec4(inv[2].z,inv[3].z,inv[2].w,inv[3].w);
	float z=depth_at(SCREEN_UV,p);
	float shade=screen_shade(SCREEN_UV,1./VIEWPORT_SIZE,vec2(inv[0].x,inv[1].y),p,z);
	ALBEDO=vec3(.004,.004,.006);
	// Smooth the stochastic component inside each 2 x 2 fragment
	// group. A depth discontinuity blocks the transfer across it.
	vec2 pixel=floor(FRAGCOORD.xy);
	vec2 sign0=1.-2.*mod(pixel,2.);
	vec2 change=vec2(dFdx(shade),dFdy(shade))*sign0;
	vec2 gap=abs(vec2(dFdx(z),dFdy(z)));
	float edge=.011+.015*z;
	vec2 mix0=1.-smoothstep(vec2(.0),vec2(edge),gap);
	ALPHA=clamp(shade+.30*dot(mix0,change),.0,.38);
}
