uniform sampler2D furrows : filter_nearest,repeat_disable;
// Metric coordinates in the frame of the terrace or garden. Phase at each
// grid vertex keeps the furrows continuous across texture and cell edges.
vec4 plot(vec2 p,vec2 address,float perturb) {
	vec3 root=textureLod(furrows,address,0.).xyz;
	float code=floor(255.*root.z+.5);
	float tag=floor(code/64.);
	if(code<.5)return vec4(.0,.0,.5,-1.);
	float scale=mod(code,64.)/44.;
	vec2 axis=vec2(cos(root.r*6.2831853),sin(root.r*6.2831853));
	float wave=(root.g+dot(p-floor(p+.5),axis)*scale+perturb*.116)*6.2831853;
	return vec4(axis*sin(wave)*scale,.5+.5*cos(wave),tag);
}
vec3 tilled(vec3 dirt,vec4 bed,float dis,float noise){
	if(bed.w<-.5)return dirt;
	float washed=season<.5?.907:(season>2.5?.823:1.);
	vec3 col=dirt*washed;
	float furrow=bed.z*bed.z;
	float family=floor(bed.w+.5);
	if(dis>22. && family<2.75){
		vec3 foliage=family<.5?vec3(.461,.463,.187):(family<1.5?vec3(.525,.332,.154):vec3(.342,.414,.164));
		vec3 green=family<1.5?vec3(.386,.461,.176):vec3(.321,.394,.157);
		float growing=season<.5?.78:(season<1.5?.0:(season<2.5?(family>1.5?.0:.16):.661));
		vec3 crop=season<.5?foliage:green;
		col=mix(col,crop*(.749+.426*noise),smoothstep(22.,193.,dis)*growing);
	}
	// After the harvest and at sowing the open earth reads as ridges.
	float relief=season>.5 && season<2.5?.317:.24;
	return col*(1.+((furrow-.48)*relief)*(1.-smoothstep(12.,88.,dis)));
}
