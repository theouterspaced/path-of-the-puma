shader_type spatial;
render_mode cull_disabled,diffuse_burley;
#include "res://materials/shared.gdshaderinc"
#include "res://materials/ridges.gdshaderinc"
varying vec3 tint;
varying vec3 locus;
varying flat float part;
varying float highlight;
varying flat float opacity;
varying flat float handed;

mat2 rot(float a) {
	float s=sin(a);
	float c=cos(a);
	return mat2(vec2(c,s),vec2(-s,c));
}

void vertex(){
	opacity=INSTANCE_CUSTOM.w;
	// Both wings share one mesh. Mirroring its transform reverses
	// triangle winding without interchanging the upper and lower vanes.
	handed=determinant(mat3(MODEL_MATRIX));
	part=round(UV2.x);
	locus=VERTEX;
	tint=CUSTOM0.rgb;
	// Custom channels are shared clocks in the two wings. The flight
	// feathers lag the wrist and flex near the tip, most at mid-stroke.
	if(part==8. || part==7. || part==11.){
		float lead=INSTANCE_CUSTOM.x;
		float turn=INSTANCE_CUSTOM.y;
		float tip=smoothstep(.022,.153,VERTEX.x);
		float twist=turn*tip*(-.271+.048*UV2.y);
		mat2 r=rot(twist);
		VERTEX.yz=r*VERTEX.yz;
		NORMAL.yz=r*NORMAL.yz;
		float lag=lead*tip*.116;
		mat2 l=rot(lag);
		VERTEX.xz=l*VERTEX.xz;
		NORMAL.xz=l*NORMAL.xz;
		VERTEX.y+=.00386*tip*turn;
	}else if(part==9. || part==10.){
		float fan=INSTANCE_CUSTOM.x*UV2.y*(part==9.?.428:.137);
		mat2 f=rot(-fan);
		VERTEX.xz=f*VERTEX.xz;
		NORMAL.xz=f*NORMAL.xz;
	}
	vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	beam=radiance(wp);
	highlight=cover(wp);
	// Small variations in warmth, without iridescent throat patches.
	tint*=vec3(1.+.079*INSTANCE_CUSTOM.z,1.+.026*INSTANCE_CUSTOM.z,1.-.024*INSTANCE_CUSTOM.z);
}

float fleck(vec2 p){
	vec2 q=fract(p*vec2(.10311,.13129));
	q+=dot(q,q.yx+13.741);
	return fract((q.x+q.y)*q.x);
}

void fragment(){
	if(opacity<.999 && opacity<fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711,.005838)))))discard;
	bool reverse=(FRONT_FACING==(handed<.0));
	if(reverse)NORMAL=-NORMAL;
	vec3 c=tint;
	float spec=.211;
	float rough=.76;
	float spark=.0;
	if(part==.0 || part==1. || part==11.){
		// Tiny overlapping contours. Softly resolve into the general
		// plumage colour before the scale becomes a source of shimmer.
		vec2 uv=UV*(part==11. ? vec2(12.,17.) : vec2(part==.0?27.:22.,part==.0?14.:8.));
		float blend=1.-smoothstep(.167,.59,length(fwidth(uv)));
		uv.x+=.5*mod(floor(uv.y),2.);
		float rnd=fleck(floor(uv));
		float x=fract(uv.x)-.5;
		float y=fract(uv.y)+.871*x*x;
		float edging=smoothstep(.681,.901,y)-smoothstep(.94,1.03,y);
		float shade=.869+.24*rnd+.143*edging;
		float mask=1.-smoothstep(-.48,.23,cos(UV.x*6.283185-1.570796));
		// Fine streaking on the throat of the large Andean form.
		float mark=1.-smoothstep(.113,.34,abs(x)+.18*max(.0,y-.31));
		float neck=part==.0?1.-smoothstep(-.014,.008,locus.z):(part==1.?smoothstep(-.008,-.001,locus.z):.0);
		shade*=(1.-mark*mask*neck*(.203+.31*rnd));
		c*=mix(1.,shade,blend);
		c+=.042*vec3(.808,1.,.69)*pow(1.-max(.0,dot(NORMAL,VIEW)),3.);
	}else if(part==2.){
		rough=.341;
		spec=.431;
	}else if(part==5. || part==6.){
		rough=.142;
		spec=.821;
		if(part==6.)spark=.151;
	}else if(part>=7.){
		float vane=abs(UV.x);
		float visible=1.-smoothstep(.15,.58,fwidth(vane));
		float shaft=1.-smoothstep(.027,.079,vane);
		float edge=smoothstep(.79,1.,vane);
		float t=UV.y-.093*vane+.027*vane*vane;
		float barb=sin(t*376.991)*.049*(1.-smoothstep(.003,.01,fwidth(t)));
		c*=1.+visible*(barb+.177*shaft-.083*edge);
		if(reverse && part==8.)c=mix(c,vec3(.736,.694,.652),.341);
		spec=.239;
		rough=.638;
	}
	ALBEDO=c*highlight;
	SPECULAR=spec;
	ROUGHNESS=rough;
	EMISSION=spark*c;
}
