shader_type spatial;
render_mode unshaded,depth_draw_never,shadows_disabled,cull_disabled,fog_disabled;
#include "res://materials/air.gdshaderinc"
#include "res://materials/shared.gdshaderinc"
uniform vec3 top_color:source_color=vec3(.07,.25,.45);
uniform vec3 middle_color:source_color=vec3(.27,.54,.81);
uniform vec3 horizon_color:source_color=vec3(.83,.86,.89);
uniform vec3 haze:source_color=vec3(.44,.68,.85);
uniform vec3 sun=vec3(1.,.5,.0);
uniform vec3 sun_tint:source_color=vec3(1.,.93,.81);
uniform float coverage=.3;
uniform float day=1.;
uniform float night=.0;
uniform float luminous=.0;
varying vec3 ray;
varying vec3 ground;
varying vec3 face;
void vertex(){
	ground=VERTEX;
	ray=VERTEX-CAMERA_POSITION_WORLD;
	ray.y-=dot(ray.xz,ray.xz)*.0000000672691;
	face=NORMAL;
	// Keep the true angular position and parallax. Only the rendered
	// distance is compressed into the last part of the depth range.
	POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*ray,1.);
	POSITION.z=CLIP_SPACE_FAR*POSITION.w;
}
void fragment(){
	vec3 dir=normalize(ray);
	vec3 n=normalize(face);
	vec3 air=air_colour(dir,sun,coverage,horizon_color,middle_color,top_color);
	float rise=dot(n,sun);
	float clear=1.-smoothstep(.03,.42,rain);
	float sunset=colour_window(sun.y);
	vec2 t=ground.xz+ground.y*vec2(.93,.37);
	vec4 a=texture(cloud,t*.00066);
	vec4 b=texture(cloud,t*.0033);
	float jagged=dot(a.rg-.5,vec2(.66,.55))+(b.y-.5)*.41;
	float snow=smoothstep(1495.,1975.,ground.y+335.*jagged+143.*n.z-498.*(1.-n.y));
	snow*=smoothstep(.24,.752,n.y+jagged*.32);
	float light=smoothstep(-.025,.05,sun.y+ray.x*.000000115);
	float diff=clamp(rise+jagged*.23,.0,1.);
	// The high, cold faces have less air above them than the nearer
	// foothills. Keep a blue skylight in their shade. The local hour at
	// the most distant peak can differ by three minutes from the plaza.
	vec3 bright=sun_tint*(.189+.854*diff)*light;
	vec3 ice=vec3(.398,.553,.741)*(.248+.509*day)+bright;
	ice+=vec3(.38,.506,.67)*luminous;
	vec3 rock=vec3(.146,.189,.258)*(.27+.31*day)+.43*bright;
	rock*=clamp(.89+.37*jagged+.211*(a.b-.37)+.163*(b.r-.5),.56,1.20);
	vec3 slope=mix(rock,ice,snow);
	// Intervening air approaches the local sky colour, especially along
	// or opposite the solar beam. Never project the sun through a ridge.
	float mu=max(.0,dot(dir,sun));
	float distance_factor=smoothstep(30000.,88500.,length(ray));
	float solar=smoothstep(.654,.996,mu);
	float view=smoothstep(.092,.817,day);
	float away=smoothstep(.05,.85,-dot(dir,sun));
	float veil=(.389+.311*distance_factor)+(.396-.232*distance_factor)*sunset;
	veil+=.094*away*sunset;
	veil=mix(1.,clamp(veil,.0,1.),clear);
	vec3 base=mix(haze,air,veil);
	base+=sun_tint*(.082*pow(mu,5.)+.148*pow(mu,18.)+.108*pow(mu,95.))*day*clear;
	float height_factor=smoothstep(.002,.031,dir.y);
	float strength=(.213-.076*distance_factor+.241*snow)*(.99-.571*solar);
	strength*=.609+.391*height_factor;
	strength*=1.-.313*sunset*(1.-snow);
	// High ice can still catch the last direct light as the valleys
	// fall into the shadow of the Earth.
	slope+=sun_tint*sunset*snow*light*.111;
	strength*=clear*(.54+.46*view+.41*luminous);
	vec3 visual=mix(base,slope,strength);
	ALBEDO=visual;
	// Draw back to front, before rain and dust, behind opaque buildings.
	ALPHA=1.;
}
