// The long strips are cut into three panels. The 32-pixel overlaps
// allow anisotropic filtering across the panel joins. Pass the continuous
// derivatives to textureGrad even when the surface changes array slice.
vec3 stone_panel(vec2 uv,float k){
	float number=mod(floor(uv.x),3.);
	float layer=number<.5?k:(k<1.5?23.:25.)+number;
	return vec3(fract(uv.x)*.9375+.03125,uv.y,k>23.5?22.:layer);
}
