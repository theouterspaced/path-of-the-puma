shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float photo_zoom=1.;
uniform sampler2D umbra:filter_linear_mipmap,repeat_disable;
void fragment(){
 float fade=1.-smoothstep(21.,46.,length(VERTEX)/photo_zoom);
 float strength=1.-smoothstep(.02,.98,dot(UV,UV));
 ALBEDO=vec3(.061,.048,.048);
 if(UV2.x>.5){
  // The earth receives a cosine-weighted shadow from the whole
  // model. Keep the filter within its own tile, including clipped
  // polygons very close to a wall.
  float layer=round(UV2.x)-1.;
  vec2 field=vec2(mod(layer,8.),floor(layer/8.));
  vec2 src=vec2(.5)+191.*UV;
  float spread=clamp(log2(max(.25,length(fwidth(src))))-.41,.0,3.);
  vec2 panel=(field*192.+src)/vec2(1536.,960.);
  strength=textureLod(umbra,panel,spread).r;
  strength*=smoothstep(.0,.073,min(min(UV.x,UV.y),1.-max(UV.x,UV.y)));
  ALBEDO=vec3(.012,.009,.008);
 }
 ALPHA=COLOR.r*strength*fade;
}
