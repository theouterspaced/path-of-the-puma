// Trace the Sun or Moon past the light's last live shadow cascade.
// The distant map contains half-float metres, including the relief.
// The live atlas on the hardware profiles still draws the near field.
#define CAST_DISTANT
uniform sampler2D cover_heights : filter_linear,repeat_disable;
uniform vec4 beyond=vec4(.0);
varying float line_of_sight;
float sunward(vec3 wp0,float depth,float lift,float beam0){
	if(beam0<.002 || beyond.w==.0 || beyond.z<=.0 || beyond.z>=15.)return 1.;
	// Take over the direct beam by the start of the hardware fade.
	// A negative range is the profile without a live shadow atlas.
	float area=beyond.w<.0 ? smoothstep(5.,18.,depth) : smoothstep(.653,.801,depth/beyond.w);
	area*=smoothstep(.0,.056,beyond.z)*(1.-smoothstep(6.,15.,beyond.z));
	if(area<.001)return 1.;
	vec2 cell=wp0.xz/2881.+.5;
	vec2 step_uv=beyond.xy/2881.;
	float top=wp0.y+lift;
	float edge=.0;
	float stride=.871;
	// Walls and small trees need close spacing at first. Widen it
	// gradually for longer paths when the hills are still in sunlight.
	float extent=min(102.,24./max(beyond.z-.18,.001));
	vec3 gap_scale=beyond.w<.0 ? vec3(6.4,1.168,.122) : vec3(3.18,.914,.045);
	for(int i=0;i<46;i++){
		float height=textureLod(cover_heights,cell+step_uv*stride,.0).r;
		float gap=height-top-beyond.z*stride;
		edge=max(edge,gap/(.32+.011*stride));
		stride+=min(gap_scale.x,gap_scale.y+gap_scale.z*stride);
		if(stride>extent || edge>1.)break;
	}
	return 1.-area*smoothstep(.0,1.,edge)*(1.-.43*rain);
}
