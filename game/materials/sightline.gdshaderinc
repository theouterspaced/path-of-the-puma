// Leave the tree intact in shadow passes. In the main view, soften the
// part of a branch between the lens and the puma. Preserve the trunk
// behind the animal, including when the orbit points steeply downwards.
uniform vec3 player_center=vec3(.0,-503.,.0);
uniform vec3 crop_eye=vec3(.0);
uniform bool show_runner=true;
float visibility_at(vec3 p,vec3 eye,bool wood){
	vec3 offset=p-crop_eye;
	vec3 travel=eye-crop_eye;
	if(dot(offset,offset)>121. || dot(travel,travel)>.0625)return 1.;
	float d=length(offset);
	// Allow close photographs to reach the petals and individual twigs.
	if(!show_runner)return wood?smoothstep(.135,.262,d):smoothstep(.106,.197,d);
	float vis=wood?smoothstep(.67,1.451,d):smoothstep(.267,.613,d);
	vec3 ray=player_center+vec3(.0,.531,.0)-crop_eye;
	float span=dot(ray,ray);
	if(show_runner && span<87.){
		float f=dot(offset,ray)/max(.0001,span);
		float along=clamp(f,.0,1.);
		vec3 gap=offset-ray*along;
		gap.y*=1.049;
		float r=wood?.499+.178*along:.344+.122*along;
		float transit=smoothstep(r-.022,r+(wood?.257:.184),length(gap));
		vis*=mix(transit,1.,smoothstep(.964,1.133,f));
	}
	return vis;
}
