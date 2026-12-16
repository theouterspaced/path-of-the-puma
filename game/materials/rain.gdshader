shader_type spatial;
render_mode unshaded,cull_disabled,shadows_disabled,depth_draw_never;
uniform float game_time=0.;
uniform float cloudburst=1.;
uniform float day=1.;
uniform sampler2D ground: filter_linear,repeat_disable;
varying float fade;
varying float splash;
void vertex(){
 vec3 eye=INV_VIEW_MATRIX[3].xyz;
 vec3 seed=INSTANCE_CUSTOM.xyz;
 float j=INSTANCE_CUSTOM.a;
 vec3 v=vec3(1.16+j*1.46,-14.5-j*4.8,.26);
 vec3 size=vec3(21.,14.,21.);
 vec3 p=mod(seed*size+v*game_time-eye,size)-size*.5;
 vec3 wp=p+eye;
 float height=textureLod(ground,wp.xz/2881.+vec2(.5),.0).r;
 float floor_gap=wp.y-height;
 fade=smoothstep(.52,1.41,length(p))*(1.-smoothstep(7.663,10.4,length(p.xz)));
 fade*=smoothstep(-.036,.068,floor_gap);
 splash=1.-smoothstep(.013,.105,floor_gap);
 vec3 q=(VIEW_MATRIX*vec4(wp,1.)).xyz;
 vec3 f=(VIEW_MATRIX*vec4(normalize(v),0.)).xyz;
 vec3 horizontal=vec3(normalize(vec2(-f.y,f.x)+.000001),0.);
 q+=horizontal*VERTEX.x*(.013+j*.01+splash*.055)+f*VERTEX.y*mix(.196+j*.196,.045,splash);
 POSITION=PROJECTION_MATRIX*vec4(q,1.);
}
void fragment(){
 vec2 uv=abs(UV*2.-1.);
 ALBEDO=mix(vec3(.271,.371,.457),vec3(.783,.858,.88),day);
 ALPHA=(1.-uv.x)*(1.-uv.y*uv.y)*fade*cloudburst*(.28+.283*splash);
}
