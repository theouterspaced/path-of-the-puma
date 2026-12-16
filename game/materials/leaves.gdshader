shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
#include "res://materials/shared.gdshaderinc"
#define GRASS_LIGHT
#include "res://materials/ridges.gdshaderinc"
#include "res://materials/valley.gdshaderinc"
uniform sampler2DArray petals:source_color,filter_linear_mipmap,repeat_disable;
#include "res://materials/sightline.gdshaderinc"
uniform float crop_radius=-10.;
// Centre and row normal in world metres on the prepared terrace.
uniform vec4 worked_row=vec4(0.);
varying float shade;
varying float layer;
varying float distance_m;
varying vec3 world_point;
varying vec3 tint;
void vertex(){
	if(UV2.x>=20.5 && UV2.x<29.5){
		// The valleys are several kilometres wide. At this distance a
		// single projected crown can replace the branch meshes.
		vec2 v=CAMERA_POSITION_WORLD.xz-MODEL_MATRIX[3].xz;
		vec2 right=normalize(vec2(v.y,-v.x)+vec2(.0001,.0));
		VERTEX.xz=VERTEX.x*vec2(dot(right,normalize(MODEL_MATRIX[0].xz)),dot(right,normalize(MODEL_MATRIX[2].xz)));
	}
	float amount=UV2.y;
	bool remote=UV2.x>8.5 && UV2.x<11.5;
	bool detailed=UV2.x<-.5 || (UV2.x>29.5 && UV2.x<36.5);
	layer=round(UV2.x)-1.;
	if(UV2.x>.389 && UV2.x<.406)layer=-.917;
	if(layer==52.){
		// One shared six-sided mesh is used for the montane sprays.
		// Each instance selects one of four texture-array layers.
		layer+=clamp(floor(COLOR.a*4.),.0,3.);
	}
	vec3 root=MODEL_MATRIX[3].xyz;
	if(detailed){
		vec2 start=vec2((UV2.x-round(UV2.x))/.49,floor(amount*.5)*.005-.13);
		root=(MODEL_MATRIX*vec4(start.x,.0,start.y,1.)).xyz;
		amount=mod(amount,2.);
	}
	if(remote || detailed){
		vec2 delta=crop_eye.xz-MODEL_MATRIX[3].xz;
		vec2 random=fract(MODEL_MATRIX[3].xz*vec2(.71,.39));
		float reach=crop_radius+dot(random,vec2(3.))-3.;
		bool near_view=length(delta)<reach;
		// Collapse the opposite detail level before rasterization.
		bool harvested=false;
		if(season>.5 && season<1.5){
			vec2 plot=MODEL_MATRIX[3].xz-worked_row.xy;
			vec2 normal=worked_row.zw;
			harvested=dot(normal,normal)>.5 && abs(dot(plot,normal))<.69
				&& abs(dot(plot,vec2(normal.y,-normal.x)))<6.27;
		}
		if(near_view==remote || harvested){VERTEX=vec3(0.);amount=.0;}
		if(remote){
			// The planted strip is longer along a row than across its furrow.
			// The younger stalks have a smaller spread. Leave a little room
			// between rows so the soil shows through on both sides of a plant.
			float breadth=layer<8.5?.817:(layer<9.5?.461:.799);
			if(season>1.5 && season<2.5)breadth=layer<8.5?.448:(layer<9.5?.326:.515);
			if(season>2.5)breadth=layer<8.5?.737:(layer<9.5?.474:.599);
			float height=clamp(1.-UV.y,.0,1.);
			float base_width=mix(breadth,.78,smoothstep(42.,123.,length(delta)));
			VERTEX.z*=base_width+height*.073;
			float factor=1.;
			if(season>.5 && season<1.5)factor=layer<8.5?.219:(layer<9.5?.202:.27);
			if(season>1.5 && season<2.5)factor=layer<8.5?.31:(layer<9.5?.264:.27);
			if(season>2.5)factor=layer<8.5?.83:(layer<9.5?.782:.682);
			VERTEX.y=(VERTEX.y+.103)*factor-.103;
			amount*=factor;
			layer=36.+season*3.+layer-8.;
		}
	}
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	if(detailed){
		// Flex stalks at their roots, parting leaves in the line of sight.
		// Keep the traveller visible even amongst ripe maize.
		amount=amount*.417+max(.0,VERTEX.y)*.163;
		vec3 axis=player_center+vec3(.0,.513,.0)-crop_eye;
		vec2 line=axis.xz;
		float along=clamp(dot(root.xz-crop_eye.xz,line)/max(.0001,dot(line,line)),.0,1.);
		vec3 via=crop_eye+axis*along;
		vec2 gap=root.xz-via.xz;
		float radius=1.09-.163*along;
		float near=1.-smoothstep(.05,radius,length(gap));
		float press=near*smoothstep(-.64,.38,via.y-root.y)*(1.-smoothstep(1.86,2.94,via.y-root.y));
		if(!show_runner || dot(axis,axis)>87.)press=.0;
		vec2 push=gap*inversesqrt(.073+dot(gap,gap));
		float height=max(.0,p.y-root.y);
		vec3 displace=vec3(.0);
		displace.xz=push*press*height*.961;
		displace.y=-height*press*(.751+.177*near);
		VERTEX+=displace*mat3(MODEL_MATRIX)/max(.01,dot(MODEL_MATRIX[0].xyz,MODEL_MATRIX[0].xyz));
		p+=displace;
	}
	float phase=dot(p.xz,vec2(.716,.453))+game_time*1.467;
	float wave=sin(phase)+.41*sin(p.z*2.15+game_time*2.482)+.3*cos(p.x*3.81+game_time*1.98);
	vec3 wind=vec3(.082,.004,.031)*(wave*amount*wind_rate);
	vec2 delta=p.xz-player_center.xz;
	if ((UV2.x<.3 || UV2.x>=5.) && (UV2.x<13. || detailed || remote) && length(delta)<.74 && abs(p.y-player_center.y)<2.12) {
		float crush=(1.-smoothstep(.0,.74,length(delta)))*min(1.,amount*3.);
		wind.xz+=normalize(delta+.0001)*crush*.328;
		wind.y-=crush*.188;
	}
	wind*=.77+.22*sin(game_time+p.x*.37);
	VERTEX+=wind*mat3(MODEL_MATRIX);
	shade=cover(p);
	beam=radiance(p);
	world_point=p+wind;
	distance_m=length(CAMERA_POSITION_WORLD-p);
	tint=vec3(1.);
	if((UV2.x<.5 || (UV2.x>4.5 && UV2.x<8.5)) && !detailed){
		tint=season<.5?vec3(.941,1.,1.):(season<1.5?vec3(1.141,.922,.928):(season<2.5?vec3(1.013,.978,1.):vec3(.798,1.062,1.012)));
	}
}
void fragment(){
	// Only the view is cut back. Sun shadows still fall through the full
	// canopy. A soft fringe keeps the stalks on either side of the cat.
	if(distance_m<11.){
		float keep=visibility_at(world_point,CAMERA_POSITION_WORLD,false);
		if(keep<1. && keep<fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711,.005838)))))discard;
	}
	vec3 c=COLOR.rgb*tint;
	float a=1.;
	if(layer>-.3){
		bool tuft=layer>3.5 && layer<6.5;
		float bias=tuft?-.223:.0;
		if(layer>35.5 && layer<47.5)bias=-.472*smoothstep(27.,118.,distance_m);
		vec4 leaf=texture(petals,vec3(UV,layer),bias);
		c*=leaf.rgb;
		a=leaf.a;
		if(layer>=28.5){
			vec3 sky=VIEW_MATRIX[1].xyz;
			if(dot(NORMAL,sky)<.0)NORMAL=-NORMAL;
			NORMAL=normalize(NORMAL+.32*sky);
			c*=layer>=35.5?1.078:1.008;
			c=mix(c,vec3(dot(c,vec3(.33,.54,.13))),.121);
		} else if(layer<3.5 || layer>11.5){
			// Use a shared light field across the fan of branches.
			vec3 sky=VIEW_MATRIX[1].xyz;
			if(dot(NORMAL,sky)<.0)NORMAL=-NORMAL;
			NORMAL=normalize(NORMAL+.21*sky);
			c*=layer<3.5?1.01:1.071;
		}else if(!FRONT_FACING) NORMAL=-NORMAL;
		if(layer>3.5 && layer<8.){
			vec3 sky=VIEW_MATRIX[1].xyz;
			if(dot(NORMAL,sky)<.0)NORMAL=-NORMAL;
			NORMAL=normalize(NORMAL+.14*sky);
			c*=layer>6.5?1.085:.868;
			if(tuft){
				float base=smoothstep(.344,.951,UV.y);
				c=clamp(c,vec3(.0),vec3(.852));
				c=mix(c,vec3(.424,.422,.201)*grass_cast(),.334*base);
			}
		}
	}
	if(layer<-.5 && !FRONT_FACING) NORMAL=-NORMAL;
	if(layer>35.5 && layer<47.5){
		// A low mip can fill the whole projection of a crop row. Keep
		// the loose outline of a clump and its shaded base across a terrace.
		float far_row=smoothstep(38.,162.,distance_m);
		float mid_row=smoothstep(11.,78.,distance_m);
		vec2 edge=abs(UV*2.-1.);
		vec2 loss=smoothstep(vec2(.59,.648),vec2(.951,.992),edge);
		float gate=max(loss.x,loss.y);
		float corner=max(.0,edge.x+edge.y-1.211);
		float foot=smoothstep(.689,.982,UV.y);
		a*=clamp(1.-(.524*gate+.307*corner)*mid_row,.0,1.);
		c=clamp(c,vec3(.0),vec3(.828));
		c=mix(c,vec3(dot(c,vec3(.288,.545,.167))),.138*mid_row);
		c*=1.-.064*mid_row-(.117+.070*foot)*far_row;
		float species=mod(floor(layer+.5),3.);
		float growth=1.-smoothstep(36.,115.,distance_m);
		// Preserve the very small sprouts between the last physical row
		// and its first distant representation. Mature grain is more opaque.
		float coverage=.0;
		float gain=.0;
		if(layer>41.5 && layer<44.5){
			coverage=species>1.5?.405:(species>.5?2.04:1.061);
			gain=species>1.5?-.076:(species>.5?-.129:-.042);
		}else if(layer>38.5 && layer<41.5){
			coverage=.126;
			gain=-.011;
		}else{
			coverage=species>1.5?.638:(species>.5?.227:.206);
			gain=species>1.5?-.091:(species>.5?-.101:.067);
			if(layer>44.5)gain=species>1.5?-.125:(species>.5?-.201:.007);
		}
		a=clamp(a*(1.+coverage*growth),.0,1.);
		c*=1.+gain*growth;
	}
	ALBEDO=c*shade*(1.-rain*.19);
	// Soften the normals on petals to carry some light through to the
	// underside. Keep the night colour tied to the ambient field.
	if(layer<-.901 && layer>-.935){
		NORMAL=normalize(NORMAL+VIEW_MATRIX[1].xyz*.296);
	}
	ROUGHNESS=(layer>3.5 && layer<6.5)?.485:.94;
	ALPHA=a;
	ALPHA_SCISSOR_THRESHOLD=(layer>19.5 && layer<28.5)?.335:.475-.265*smoothstep(8.,58.,distance_m)-.08*smoothstep(85.,227.,distance_m);
}
