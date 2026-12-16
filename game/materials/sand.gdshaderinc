// The three sandy areas share an atlas. Preserve a wide unbroken
// field in the middle and break the surface where feet converge.
vec3 marks(vec2 p){
	vec2 q;
	if(p.x>410.) {
		q=(p-vec2(430.,292.))*1.75+vec2(7.5,771.5);
	}else if(p.y< -780.) {
		q=(p+vec2(566.,988.))*1.096+vec2(389.5,771.5);
	}else {
		q=(p+vec2(228.,80.))*2.5+vec2(7.5,8.5);
	}
	return texture(surfaces,vec3(q/1024.,29.)).rgb;
}
// Wind moves the loose fraction into drifts. Give these a much
// broader range of scales than the fine sand texture. Dark grains
// collect where the surface is compacted. Use the same wind field
// on the lower-cost terrain to keep the plaza continuous.
vec3 compress_sand(vec3 color0,float wear,float steps,float powder,float amount,float variation,float wet,vec2 p,float dist,out vec2 slope){
	vec2 wind=vec2(.863*p.x+.505*p.y,-.505*p.x+.863*p.y);
	vec4 slip=texture(cloud,wind*vec2(.064,.137));
	vec2 tide=p+(.25*slip.ar+.153*slip.bg);
	vec4 dust=texture(grit,tide*.0376,-.399);
	float light=variation-.5;
	float distance_mix=smoothstep(4.,15.,dist);
	float wave=(slip.b-.5)*.089+(slip.g-.5)*.108;
	float bed=(dust.a-.5)*.259+(dust.b-.5)*.029;
	bed*=.431+.361*distance_mix;
	float swale=smoothstep(.05,.79,(.59*slip.a+.41*slip.g)-bed);
	float furrow=.582*wear+.418*steps;
	float damp=wet*swale;
	float strength=(.946+.257*light+.31*(slip.r-.5))*amount;
	vec3 pressed=vec3(.141,.171,.178)*furrow;
	vec3 clay=vec3(.0,.026,.048)*(slip.g-.5-.46*bed);
	float loose=powder*.094+(wave+bed)*(.871+.27*swale);
	slope=(dust.rg-.5)*(.122-.049*furrow)*amount;
	return color0*(1.+strength*(vec3(loose-.028)+clay-pressed*(1.+damp*.523)-.122*damp));
}
