// The same direction on the pitch and the bundled edge. Quantizing
// the bearing keeps two separately packed sets of normals in phase.
vec2 roof_coord(vec3 p,vec2 outwards) {
	float tick=.012271846303085;
	float face=round(atan(-outwards.x,outwards.y)/tick)*tick;
	return vec2(dot(p.xz,vec2(cos(face),sin(face))),-p.y);
}
// One set of longer stems carries across both meshes, with a finer
// layer of broken filaments and a slight sag between binding points.
vec3 straw_course(vec2 frame,vec3 color,float weight) {
	vec3 stroke=texture(cloud,frame*vec2(.236,.098)).rgb;
	vec2 phase=frame+vec2(.027,.095)*(stroke.rb-.5);
	vec3 tuft=texture(surfaces,vec3(phase*vec2(.386,.293),6.),.308).rgb;
	vec3 fiber=texture(surfaces,vec3(frame*vec2(1.046,.516)+.237,6.),.593).rgb;
	vec3 warm=vec3(.652,.512,.293);
	vec3 grass=mix(tuft,warm,.081)*(.846+.293*stroke.y);
	float dry=dot(fiber,vec3(.347,.521,.132));
	// A sparse inner course. Use the real pixel footprint to integrate
	// narrow fibres into a mass of straw at a distance or a grazing angle.
	vec3 sliver=texture(surfaces,vec3((frame+.33*phase)*vec2(1.294,.389)+.421,6.),.937).rgb;
	float straw=dot(sliver,vec3(.347,.521,.132));
	grass*=clamp(1.+1.173*(dry-.523)+1.379*(straw-.522),.352,1.671);
	return mix(color,grass,weight);
}
