// Compact rendering omits directional shadow maps. Intersect the beam
// with the reveal, the battered facade and the edge of the eaves instead.
// Distances are measured in the local frame of tools/architecture.py.
float transmission(vec3 site,vec3 source,vec4 holes,vec4 head,vec4 span,vec4 loc){
	if(source.y<.012)return .0;
	vec2 along=source.xz/source.y;
	float tilt=head.w>.5?.043:.036;
	float middle=.5*(holes.y-1.);
	float clear=span.x*.5-middle*holes.z-.5*holes.w-.161;
	if(holes.y>1.)clear=min(clear,.5*(holes.z-holes.w)-.081);
	bool rebate=head.w>1.5 && clear>.451 && span.w-head.x>.426 && !(floor(head.w)==3. && holes.y==3.);
	float setback=rebate?.319*holes.x:.0;
	// The exterior face slopes into the room. Project the hit onto
	// that plane, then test the opposite side of the same door.
	float t=site.y-site.z*tilt;
	float rate=1./(1.+tilt*along.y);
	vec2 travel=max(vec2(.0),vec2((t-setback)*rate,site.y-holes.x));
	vec2 at=site.x+along.x*travel;
	float gate=(clamp(round(at.x/holes.z+middle),.0,holes.y-1.)-middle)*holes.z;
	vec2 heights=site.z+along.y*travel;
	vec2 edges=.5*holes.w*(1.-.26*heights/head.x)-abs(at-gate);
	float gap=min(min(edges.x,edges.y),head.x-max(heights.x,heights.y));
	if(rebate){
		float a=max(.0,t*rate);
		float outside=site.z+along.y*a;
		float header=.477*min(span.w-head.x-.066,.546);
		float margin=.497*min(.638,clear);
		float edge=.5*holes.w*(1.-.26*outside/head.x)-abs(site.x+along.x*a-gate);
		gap=min(gap,min(edge+margin,head.x+header-outside));
	}
	if(head.w<.5){
		// Lower envelope of the front timber. Diameter variation and
		// position match the paired eight-sided beams in lintels.hewn.
		vec2 origin=loc.xy+loc.zw*gate+vec2(-loc.w,loc.z)*span.y*.5;
		float k=sin(dot(origin,vec2(17.341,.314)));
		float depth=holes.x-.036*head.x;
		float width=.317*depth;
		float centre=.036*head.x+.186*depth;
		float extent=.97*length(vec2(.116+.014*k,width*along.y));
		float height=head.x+.065-.003*k+centre*along.y-extent;
		gap=min(gap,height-site.z-along.y*site.y);
	}else if(site.z<.067){
		// The sill stands just proud of the earthen floor.
		float h=site.z+along.y*(site.y-holes.x-.0345);
		gap=min(gap,h-.068);
	}
	float outside_height=site.z+along.y*(site.y+head.y);
	gap=min(gap,span.w-.009-outside_height);
	float blur=.029+.0061*site.y;
	return smoothstep(-blur,blur,gap);
}
