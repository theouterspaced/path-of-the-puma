// At low altitude a light may sit behind a mountain more than ten
// kilometres away. Sample three terrain horizons, including one
// above the roofline, to preserve parallax up a wall or a tall tree.
// The moving near shadow map remains responsible for the street itself.
uniform sampler2DArray horizons : filter_linear,repeat_disable;
uniform vec4 terrain_sun=vec4(.0,.0,.0,2.);
varying float beam;
float radiance(vec3 v){
	if(terrain_sun.w>=1.02)return 1.;
	if(terrain_sun.w<=-.032)return .0;
	float rising=terrain_sun.w;
#ifdef OUTER_SLOPES
	vec2 address=.5+v.xz/(361.*56.);
#else
	vec2 address=.5+v.xz/(361.*8.);
#endif
	vec4 a=textureLod(horizons,vec3(address,terrain_sun.x),.0);
	vec4 b=textureLod(horizons,vec3(address,terrain_sun.y),.0);
	vec4 sample0=mix(a,b,terrain_sun.z);
#ifdef OUTER_SLOPES
	float horizon=sample0.a;
	float edge=.027;
#else
	vec2 ref=textureLod(horizons,vec3(address,140.),.0).rg;
	float base=dot(ref,vec2(256.,1.))*(255./160.)-72.;
	float h=v.y-base;
	// Invert the signed square-root encoding after interpolation.
	vec3 e=sample0.rgb*sample0.rgb*1.022-.022;
	float lower=mix(e.x,e.y,clamp(h/2.15,-1.1,1.));
	float horizon=mix(lower,e.z,clamp((h-2.15)/9.85,.0,1.65));
	float edge=.0055+.079*clamp(e.x-e.z,.0,.233);
#endif
	return smoothstep(horizon-edge,horizon+edge,rising);
}

// Diffuse and dielectric lobes follow the surface model. Terrain screening
// applies to direct sky light only. Hearth lights, bounced light and light
// scattered by the sky still illuminate the shadowed side of the valley.
float edge_falloff(float c){
	float t=clamp(1.-c,.0,1.);
	return t*t*t*t*t;
}
#ifdef ROOM_LIGHT
varying float gate_transmission;
#endif
#ifdef SCENIC_SUN
varying float basin_shade;
#endif
void light(){
	float nl=dot(NORMAL,LIGHT);
	float raw=clamp(nl,.0,1.);
	float amount=LIGHT_IS_DIRECTIONAL?beam:1.;
#ifdef ROOM_LIGHT
	if(LIGHT_IS_DIRECTIONAL)amount*=gate_transmission;
#endif
	float visible=ATTENUATION;
#ifdef SCENIC_SUN
	if(LIGHT_IS_DIRECTIONAL)visible=min(visible,basin_shade);
#endif
#ifdef CAST_DISTANT
	if(LIGHT_IS_DIRECTIONAL)visible=min(visible,line_of_sight);
#endif
	vec3 ray=LIGHT_COLOR*(visible*amount/PI);
#ifdef GRASS_LIGHT
	float k=1.+ROUGHNESS;
	DIFFUSE_LIGHT+=ray*(max(.0,nl+ROUGHNESS)/(k*k));
#elif defined(STONE_LIGHT)
	DIFFUSE_LIGHT+=ray*raw;
#else
	float f=clamp(dot(NORMAL,VIEW),.001,1.);
	vec3 h=normalize(VIEW+LIGHT+vec3(.000001));
	float g=max(.0,dot(h,LIGHT));
	float rim=2.*ROUGHNESS*g*g-.5;
	DIFFUSE_LIGHT+=ray*raw*(1.+rim*edge_falloff(f))*(1.+rim*edge_falloff(raw));
	float r=max(.037,ROUGHNESS*ROUGHNESS);
	float nh=clamp(dot(NORMAL,h),.0,1.);
	float d=r/(1.-(1.-r*r)*nh*nh);
	float v=.5/max(.0001,mix(2.*f*raw,f+raw,r));
	vec3 fr=mix(vec3(.0068),ALBEDO,METALLIC);
	fr=mix(fr,vec3(clamp(50.*fr.g,.0,1.)),edge_falloff(g));
	SPECULAR_LIGHT+=ray*fr*(SPECULAR_AMOUNT*raw*v*d*d);
#endif
}
