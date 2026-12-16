uniform float season=0.;
// 0. Ripening, 1. After harvest, 2. Sowing, 3. Rains.
// Hue follows the local water and slope maps in every view.
float pasture(float water){
	if(season<.5)return clamp(.087+water*.947,0.,1.);
	if(season<1.5)return water*water*.398;
	if(season<2.5)return clamp(water*.875-.098,.0,1.);
	return clamp(.469+water*.797,.0,1.);
}
vec3 grass_cast(){
	if(season<.5)return vec3(.924,.956,1.028);
	if(season<1.5)return vec3(1.036,.922,.967);
	if(season<2.5)return vec3(1.015,.964,.985);
	return vec3(.826,.999,1.047);
}
