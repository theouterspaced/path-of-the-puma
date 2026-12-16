// A small analytic shadow for the software renderer. The pose is reduced
// to tapered segments in the light's coordinate frame. Test against the
// receiving fragment so the shadow follows steps, ledges and riverbanks.
uniform vec4 puma_source = vec4(0.0);
uniform mat3 puma_light;
uniform vec4 puma_shape[32];

float band_shadow(vec3 q, vec4 a, vec4 b) {
	vec4 span=b-a;
	float along=clamp(dot(q.xy-a.xy,span.xy)/max(0.000001,dot(span.xy,span.xy)),0.,1.);
	vec4 spot=a+along*span;
	float depth=spot.z-q.z;
	float soft=min(.12,.014+.037*max(0.,depth));
	float d=length(q.xy-spot.xy);
	return smoothstep(-spot.w,.038,depth)*(1.-smoothstep(spot.w-soft,spot.w+soft,d));
}

float silhouette(vec3 wp0){
	if(puma_source.w<=0.) return 1.;
	vec3 q=puma_light*(wp0-puma_source.xyz);
	float d2=dot(q.xy,q.xy);
	if(d2>2.88||q.z>1.71||q.z< -12.) return 1.;
	float shade=0.;
	for(int k=0;k<4;k++) shade=max(shade,band_shadow(q,puma_shape[k],puma_shape[k+1]));
	for(int k=5;k<25;k+=5){
		for(int j=0;j<4;j++) shade=max(shade,band_shadow(q,puma_shape[k+j],puma_shape[k+j+1]));
	}
	for(int k=25;k<31;k++) shade=max(shade,band_shadow(q,puma_shape[k],puma_shape[k+1]));
	return 1.-puma_source.w*beam*shade*(1.-smoothstep(6.,12.,-q.z));
}
