uniform sampler2D grit:filter_linear_mipmap_anisotropic,repeat_enable;
float pasture_tone(vec2 p,float dis){
	vec2 uv=vec2(.62*p.x-.78*p.y,.78*p.x+.62*p.y)*.001831;
	vec2 a=texture(grit,p*.00561).ba-.5;
	vec2 b=texture(grit,uv).ba-.5;
	float height=dot(a,vec2(.39,.096))+dot(b,vec2(.287,.128));
	return 1.+height*smoothstep(57.,236.,dis);
}
