uniform sampler2D portals:filter_nearest,repeat_disable;
uniform bool direct_aperture=false;
// Integral of cosine-weighted sky over a trapezoid. Walk the four
// great-circle arcs of the projection of the doorway on a unit sphere.
vec3 arc_pair(vec3 a,vec3 b){
	vec3 v=cross(a,b);
	float length2=dot(v,v);
	return v*(acos(clamp(dot(a,b),-.999999,.999999))*inversesqrt(max(1.e-9,length2)));
}
float sky_opening(vec3 view,vec3 n,vec4 holes,vec4 head,float ceiling){
	float depth=view.y;
	float below=-view.z;
	float above=min(head.x,ceiling-(ceiling-view.z)*head.y/(max(.01,depth+head.y)))-view.z;
	if(above<=below)return .0;
	float half0=holes.w*.5;
	float half1=half0*(1.-.26*(above+view.z)/head.x);
	// From an oblique angle the inner reveal masks part of the outside
	// plane. Project the two edges before calculating the solid angle.
	float s=depth/max(.001,depth-holes.x);
	vec2 l=view.x-vec2(half0,half1);
	vec2 r=view.x+vec2(half0,half1);
	l=max(l,l*s);
	r=min(r,r*s);
	if(l.x>=r.x)return .0;
	// A slanting reveal can leave a triangular sliver. Integrate
	// to its actual apex, even when the projected head is hidden.
	if(l.y>r.y){
		float top_fraction=(r.x-l.x)/max(.000001,r.x-l.x+l.y-r.y);
		l.y=mix(l.x,l.y,top_fraction);
		r.y=l.y;
		above=mix(below,above,top_fraction);
	}
	if(above<0.)above=max(below,above*s);
	if(below>0.)below=min(above,below*s);
	vec3 a=normalize(vec3(l.x,depth,below));
	vec3 b=normalize(vec3(l.y,depth,above));
	vec3 c=normalize(vec3(r.y,depth,above));
	vec3 d=normalize(vec3(r.x,depth,below));
	vec3 radiant=arc_pair(a,b)+arc_pair(b,c)+arc_pair(c,d)+arc_pair(d,a);
	return max(.0,dot(n,radiant))*.15915494;
}
#include "res://materials/aperture.gdshaderinc"
// A floor and two return walls meet at a different angle to the
// sky than a clear stretch of wall. Form a narrow occlusion at the
// intersection and a wider band from the light lost to the other face.
float room_edge(float off){
	float d=max(.0,off);
	return (1.-smoothstep(.19,.69,d))/(1.+6.8*d);
}
vec3 room_light(float code,vec3 surface,vec3 p,vec3 normal0,float mat,out float direct,out float reflected){
	// Four RGBA texels per room carry centre and orientation, section,
	// door count and spacing, head height, eave depth and construction.
	int idx=clamp(int(floor(-code-31.5)),0,4095);
	ivec2 cell=ivec2((idx%32)*4,idx/32);
	vec4 loc=texelFetch(portals,cell,0);
	vec4 span=texelFetch(portals,cell+ivec2(1,0),0);
	vec4 holes=texelFetch(portals,cell+ivec2(2,0),0);
	vec4 head=texelFetch(portals,cell+ivec2(3,0),0);
	vec2 front=vec2(-loc.w,loc.z);
	vec2 v=p.xz-loc.xy;
	vec3 site=vec3(dot(v,loc.zw),max(.043,span.y*.5-dot(v,front)),p.y-span.z);
	vec3 to_sun=vec3(dot(sun.xz,loc.zw),dot(sun.xz,front),sun.y);
	vec3 n=vec3(dot(normal0.xz,loc.zw),dot(normal0.xz,front),normal0.y);
	direct=1.;
	reflected=.0;
	if(head.z<.999)return surface*1.364;
	if(direct_aperture)direct=transmission(site,to_sun,holes,head,span,loc);
	float middle=.5*(holes.y-1.);
	float closest=clamp(round(site.x/holes.z+middle),.0,holes.y-1.);
	// The sill and inner jambs see an open half-space. Fade towards
	// the inside of the recess and keep the stone cooler than the earth.
	if(mat==4. || (site.y<holes.x+.005 && abs(n.x)>.5)){
		float depth=smoothstep(.0,holes.x+.064,site.y);
		float warm=max(.0,to_sun.y)*(1.-rain);
		float edge=abs(site.x-(closest-middle)*holes.z)/(.5*holes.w);
		float sunlit=clamp(.872+.22*warm+.16*max(.0,n.z),.65,1.18);
		float opening=1.-smoothstep(.731,1.18,edge);
		reflected=(.121+.632*daylight)*(.83-.34*depth)*sunlit*(.59+.41*opening);
		return surface*vec3(1.064,1.058,1.013);
	}
	// Work in the same room coordinates as the trapezoidal door.
	// Use the shorter path to the wall or one of the two inner jambs
	// so no band runs across the open doorway.
	float side_gap=span.x*.5-abs(site.x)-holes.x;
	float back_gap=span.y-site.y-holes.x;
	float jamb=max(.0,holes.w*.5*(1.-.26*site.z/head.x)-abs(site.x-(closest-middle)*holes.z));
	float front_gap=length(vec2(max(.0,site.y-holes.x),jamb));
	float run=min(front_gap,back_gap);
	float reach=room_edge(site.z-.012);
	if(mat==17.){
		float loss=(1.-.373*room_edge(side_gap))*(1.-.373*room_edge(run));
		surface*=vec3(loss,mix(loss,1.,.028),mix(loss,1.,.061));
	}else if(mat==.0){
		// Contents retain their bright upper faces. Darken the undersides
		// near the earth and the part directly against the stone.
		float low=.174*reach*(1.-.91*max(.0,n.z));
		float contact=room_edge(min(side_gap,run));
		surface*=(1.-low)*(1.-.178*contact);
	}else if(abs(n.z)<.59){
		float clearance=abs(n.x)>.5?run:side_gap;
		surface*=(1.-.316*reach)*(1.-.223*room_edge(clearance));
	}
	float light=.0;
	float inner=.0;
	for(int j=-2;j<=2;j++){
		float k=closest+float(j);
		if(k<.0 || k>=holes.y)continue;
		float gap=(k-middle)*holes.z-site.x;
		vec3 vector0=vec3(gap,site.y,site.z);
		float axis=gap*gap+site.y*site.y;
		float solid=holes.w*head.x;
		float facing=dot(n,normalize(vec3(gap,site.y,.57*head.x-site.z)));
		float influence=1.-smoothstep(1.96,2.5,abs(gap)/holes.z);
		float bounce=influence*solid/(.589*solid+axis+.317*site.z*site.z);
		inner+=bounce;
		if(stone_detail>.5){
			light+=influence*sky_opening(vector0,n,holes,head,span.w);
		}else{
			float f=site.y*inversesqrt(axis+.131*solid);
			light+=.205*bounce*f*max(.0,facing)/(1.+.22*abs(gap));
		}
	}
	// The fractional part marks the small windows in the two
	// eastern rooms. Their axis is perpendicular to the front.
	if(head.w>3.1 && head.w<3.3){
		for(int e=0;e<2;e++){
			if(e>0 && head.w<3.2)break;
			float side=1.-2.*float(e);
			float depth=span.x*.5-side*site.x;
			vec3 view=vec3(span.y*.5-site.y,max(.023,depth),site.z-1.449);
			vec3 toward=vec3(-n.y,side*n.x,n.z);
			vec3 opening=vec3(view.x,view.y,.33-view.z);
			float effect=.251/(.213+dot(opening,opening));
			inner+=effect*.813;
			if(stone_detail>.5){
				light+=.872*sky_opening(view,toward,vec4(holes.x,1.,1.,.383),vec4(.66,.71,1.,1.),span.w-1.449);
			}else{
				vec3 ray=normalize(opening);
				light+=.212*max(.0,dot(toward,ray))*effect*ray.y;
			}
		}
	}
	float high=smoothstep(.36,1.0,site.z/span.w);
	float shelter=smoothstep(.22,.914,max(abs(2.*site.x/span.x),site.y/span.y));
	float strength=.43+.57*daylight;
	float sunlit=max(.0,to_sun.y)*beam*(1.-rain);
	reflected=(.164+.899*daylight)*min(.845,light*3.573+inner*(.242+.104*sunlit));
	vec3 tint=mix(vec3(1.04,.99,.928),vec3(1.119,1.01,.85),sunlit);
	vec3 bright=vec3(1.117,1.077,1.034)*smoothstep(.002,.334,light);
	return surface*(tint+.147*bright)*(1.003-.123*shelter-.102*high+.109*inner*strength);
}
