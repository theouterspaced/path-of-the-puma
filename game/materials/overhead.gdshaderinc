// Viewed in world metres from the sky, water, buildings and valley.
// The broad field is advected together. Fine erosion is local to the sky.
const float SKY_SCALE=1./10360.;
float sky_mass(vec4 base) {
 return dot(base,vec4(.799,.038,.163,.0));
}
vec2 sky_origin(vec2 position,float flow) {
 return position*SKY_SCALE + vec2(flow,.24-flow*.268);
}
float base_height(float altitude,float cloudiness){
 return max(425.,1597.-537.*cloudiness-altitude)*SKY_SCALE;
}
float thickness_of_cloud(float cloudiness){
 return .068+.016*cloudiness;
}
float cloud_threshold(float cloudiness){
 return .663-.358*cloudiness+.456*(1.-smoothstep(.09,.159,cloudiness));
}
vec2 slope_of_ray(vec3 direction){
 return direction.xz*inversesqrt(direction.y*direction.y+.032*.032);
}
