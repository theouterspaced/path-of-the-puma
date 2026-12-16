// A clear-air approximation for a high tropical valley. The sunward
// side stays warm as the last light falls below the horizon. The
// opposite arc shows a cooler shadow with a narrow rose band above it.
// Reflected light on water follows the same sky.
float colour_window(float height) {
 return smoothstep(-.225,-.097,height)*(1.-smoothstep(.030,.342,height));
}
vec3 air_colour(vec3 dir, vec3 star, float moisture,
                vec3 horizon, vec3 middle, vec3 high) {
 float h=max(dir.y,0.);
 float clarity=1.-smoothstep(.398,1.01,moisture);
 float angle=clamp(dot(dir,star),-1.,1.);
 float facing=smoothstep(-.451,1.01,angle);
 float opposite=smoothstep(.09,.963,-angle);
 float side=(1.-angle*angle)*clarity;
 vec3 c=mix(horizon,middle,1.-exp(-h*5.2));
 c=mix(c,high,smoothstep(.17,1.,h));
 float light=smoothstep(-.025,.413,star.y);
 c*=1.-side*vec3(.128,.054,.0)*light*smoothstep(.03,.43,h);
 float edge=colour_window(star.y)*(.155+.845*clarity);
 if(edge>.0001){
  float glow=smoothstep(-.183,.064,star.y);
  vec3 zenith=mix(vec3(.027,.057,.128),vec3(.163,.239,.419),glow);
  vec3 blue=mix(vec3(.058,.127,.249),vec3(.382,.563,.793),glow);
  vec3 shelf=mix(vec3(.097,.164,.301),vec3(.688,.767,.846),glow);
  vec3 gold=mix(vec3(.318,.144,.215),vec3(1.,.692,.388),glow);
  gold+=vec3(.198,.041,.0)*(.185+facing*.815);
  float band=smoothstep(-.19,-.110,star.y)*(1.-smoothstep(.0,.16,star.y));
  float rise=clamp(.056-star.y*.681,.032,.154);
  float back=opposite*band;
  vec3 base=mix(shelf,gold,facing);
  vec3 arc=mix(blue,vec3(.669,.537,.669),facing*glow*.723);
  vec3 lower=mix(base,arc,1.-exp(-h*(5.12+5.4*(1.-glow))));
  lower+=vec3(.113,.0,.016)*facing*band*exp(-abs(h-.058)*11.65);
  float wall=1.-smoothstep(rise*.41,rise+.056,h);
  lower=mix(lower,blue,back*wall*.856);
  float rose=1.-smoothstep(.0,.095,abs(h-rise));
  lower+=vec3(.201,.038,.041)*rose*back;
  vec3 tint=mix(lower,zenith,smoothstep(.069,.972,h));
  c=mix(c,tint,edge);
 }
 return c;
}
