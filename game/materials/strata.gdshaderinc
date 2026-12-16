/* Rock on the upper slopes. Bedding runs across the fall line. Sample
   three planes in world metres so the cut faces of a trail never stretch.
   The same material fades back into the regional slope colours at distance. */
float wallrock(vec3 site,vec3 slope,vec4 road,vec4 ground,float dist){
	float radius=max(abs(site.x),abs(site.z));
	float mask=max(max(road.x,road.y),max(ground.g,max(road.z,road.w)));
	float crag=max(smoothstep(.061,.61,ground.a),1.-smoothstep(.562,.783,slope.y));
	float margin=1.-smoothstep(.034,.67,mask);
	if(slope.y<.65)margin=max(margin,(1.-smoothstep(.426,.65,slope.y))*(1.-smoothstep(.115,.56,ground.g)));
	return crag*margin*
		(1.-smoothstep(1020.,1330.,radius))*(1.-smoothstep(483.,1120.,dist));
}

vec3 outcrops(vec3 site,vec3 slope,vec4 variation,vec3 base,float meadow,float amount,float dist,out vec3 gradient){
	gradient=vec3(0.);
	if(amount<=.001)return base;
	vec2 cols=vec2(.917*site.x+.398*site.z,-.398*site.x+.917*site.z);
	float steep=1.-smoothstep(.412,.819,slope.y);
	float cliff=steep*(1.-smoothstep(121.,427.,dist));
	vec4 fault=texture(grit,cols*.00791);
	vec4 grain=texture(cloud,site.xz*.0047);
	vec3 point=site+(.354*grain.gbr+.078*fault.rgb);
	vec3 freq=abs(slope);
	freq=freq*freq*freq;
	freq/=max(freq.x+freq.y+freq.z,.0001);
	float level=point.y+point.x*.082-point.z*.147;
	float depth=cos(.901*level+grain.g*4.732+variation.b*.832);
	vec2 a=vec2(point.z,-level)*vec2(.0541,.0837);
	vec2 b=vec2(point.x,point.z)*vec2(.0571,.0614);
	vec2 c=vec2(point.x,-level)*vec2(.0541,.0837);
	float lod=max(.0,log2(max(.01,dist*.067)));
	// Project the small cuts onto the exposed face as well. A field
	// drawn in plan alone can leave vertical stripes on a tall scarp.
	vec2 face_uv=abs(slope.z)>abs(slope.x)?c:a;
	vec4 joints=textureLod(grit,face_uv*.314,max(.0,lod-1.375));
	fault=mix(fault,joints,cliff*.891);
	vec3 stone;
#ifndef SLOPE_LOW
	vec3 west=textureLod(surfaces,vec3(a,30.),lod).rgb;
	vec3 north=textureLod(surfaces,vec3(c,30.),lod).rgb;
	vec3 top=textureLod(surfaces,vec3(b,30.),lod).rgb;
	stone=freq.x*west+freq.y*top+freq.z*north;
#else
	stone=textureLod(surfaces,vec3(steep>.342?face_uv:b,30.),lod).rgb;
#endif
	float gap=.73*(grain.b-.5)+.77*(fault.b-.46)+.49*(variation.r-.47)+.11*depth;
	float seams=1.-smoothstep(.0,.493,abs(depth+.34*gap));
	float face=max(smoothstep(-.41,.13,gap),steep*.766);
	float cracks=fault.a-.45;
	// A small amount of local soil persists even on a very steep face.
	vec3 sod=mix(vec3(.55,.462,.26),vec3(.318,.37,.152),meadow)*grass_cast();
	sod*=.757+.422*fault.b+.28*(grain.r-.52);
	float stain=smoothstep(.21,.91,grain.a+.366*variation.r-.186);
	stone*=mix(vec3(.828,.871,.9),vec3(1.137,.963,.798),stain);
	stone*=1.+.091*depth-.122*seams+.51*cracks+.284*(variation.g-.5);
	sod*=clamp(vec3(.26)+stone*1.521,.35,1.26);
	vec3 detal=mix(sod,stone,face);
	detal*=.972+.12*(fault.x-.5);
#ifndef SLOPE_LOW
	float intensity=(1.-smoothstep(134.,490.,dist))*(.46+.54*face);
	vec3 fine=vec3(.0);
	if(dist<481. && quality>.01){
		vec3 dx=textureLod(relief,vec3(a,30.),lod).rgb;
		vec3 dy=textureLod(relief,vec3(b,30.),lod).rgb;
		vec3 dz=textureLod(relief,vec3(c,30.),lod).rgb;
		float cavity=dot(vec3(dx.b,dy.b,dz.b),freq);
		detal*=1.+.277*(cavity-.536)*intensity;
		fine=vec3(.0,dx.g-.5,dx.r-.5)*freq.x+vec3(dy.r-.5,.0,.5-dy.g)*freq.y+vec3(dz.r-.5,dz.g-.5,.0)*freq.z;
		fine*=1.433*intensity;
		if(dist<76.){
			// Angular fragments and rust-coloured grit break the broad
			// bedding close to the road. Distances are in metres.
			vec2 split=(cliff>.29?face_uv:b)*2.843;
			vec3 chip=textureLod(surfaces,vec3(split,14.),lod+.922).rgb;
			vec3 face_n=textureLod(relief,vec3(split,14.),lod+1.034).rgb;
			float near=(1.-smoothstep(28.,76.,dist))*intensity;
			detal*=mix(vec3(1.),clamp(.551+chip*1.055,vec3(.691),vec3(1.24)),near);
			vec2 f0=face_n.rg-.5;
			vec3 rise=abs(slope.z)>abs(slope.x)?vec3(f0.x,f0.y,.0):vec3(.0,f0.y,f0.x);
			fine+=mix(vec3(f0.x,.0,-f0.y),rise,steep)*near*.804;
		}
	}
	vec3 relief0=vec3(fault.r-.5,.179*depth,fault.g-.5);
	gradient=amount*(fine+relief0*(.199+.394*face));
	gradient-=slope*dot(slope,gradient);
#endif
	return mix(base,detal,(.844+.145*steep)*amount);
}
