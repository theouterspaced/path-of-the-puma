shader_type spatial;
render_mode diffuse_burley;
#include "res://materials/shared.gdshaderinc"
#define ROOM_LIGHT
#include "res://materials/ridges.gdshaderinc"
uniform vec3 sun=vec3(.4,.5,.3);
uniform float daylight=1.;
uniform float stone_detail=1.;
#include "res://materials/doorways.gdshaderinc"
varying flat float room;
uniform sampler2D poses : filter_linear, repeat_disable;
uniform sampler2D palette : source_color, filter_nearest, repeat_disable;
uniform sampler2DArray surfaces : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2DArray woven : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float frame_height;
uniform vec4 talking;
uniform vec3 sung;
varying vec2 weave;
varying vec3 dye;
varying float kind;
varying vec3 local;
varying vec3 wp;
varying float dissolve;
varying vec3 fur2;

mat4 joint(float index,float f){
 vec2 a=vec2((index*3.0+.5)/96.,(f+.5)*frame_height);
 vec2 w=vec2(1./96.,.0);
 vec4 x=textureLod(poses,a,0.);
 vec4 y=textureLod(poses,a+w,0.);
 vec4 z=textureLod(poses,a+w*2.,0.);
 return transpose(mat4(x,y,z,vec4(0.,0.,0.,1.)));
}
mat4 pose(float t,vec2 attr){
 float j=floor(attr.x+.5);
 float id1=mod(j,32.);
 float id2=floor(j/32.);
 mat4 m=joint(id1,t);
 if(attr.y>.002){
  m=m*(1.-attr.y)+joint(id2,t)*attr.y;
 }
 return m;
}
// Pattern layers take separate colours from the dyer palette. Reserve
// the most elaborate bands for a minority of tunics. Wrapping cloths
// share the same yarns but have their own arrangement.
vec2 cloth_type(float code, float id){
 bool fine=(id>=64.&&id<=96.);
 float x=mod(id*7.+floor(id*.203),13.);
 if(code<28.5){
  float choice=fine?(x<2.?2.:x<6.?3.:x<10.?4.:5.):(x<6.?0.:x<10.?1.:x<12.?2.:3.);
  return vec2(3.,choice);
 }
 if(code<29.5)return vec2(3.,6.+(fine?2.+mod(id,2.):(x<5.?0.:x<10.?1.:2.)));
 if(code<30.5)return vec2(5.,10.+(fine?2.+mod(id,2.):(x<6.?0.:x<11.?1.:2.)));
 if(code<31.5)return vec2(5.,14.+(fine||x>=7.?1.:0.));
 if(code<32.5)return vec2(4.,16.+mod(id,2.));
 if(code<33.5)return vec2(5.,18.+mod(id,2.));
 if(code<34.5)return vec2(4.,20.+mod(id,2.));
 return vec2(7.,22.+(fine||x>9.?1.:0.));
}
// Keep the traveller in sight when a pedestrian or animal passes
// between the camera and the runner. Test an upright column in world
// space so that the whole figure fades as a unit. Keep its shadow.
uniform vec3 player_center=vec3(.0,-503.,.0);
uniform vec3 crop_eye=vec3(.0);
uniform bool show_runner=true;
float between(vec3 foot,float height,vec3 ray,float span,float width){
 vec3 b=foot-crop_eye;
 float f=clamp(dot(b.xz,ray.xz)/max(.0001,dot(ray.xz,ray.xz)),.0,1.);
 b.y=clamp(f*ray.y,b.y+.083,b.y+height);
 float along=dot(b,ray)/span;
 float gap=length(b-ray*clamp(along,.0,1.));
 float radius=width+.174*f;
 float fade=(1.-smoothstep(radius,radius+.276,gap))*(1.-smoothstep(.849,1.027,along));
 return fade;
}
float cover_runner(vec3 foot,mat3 axes,vec3 eye,bool human){
 vec3 offset=foot-crop_eye;
 vec3 travel=eye-crop_eye;
 if(!show_runner || dot(offset,offset)>116. || dot(travel,travel)>.0625)return .0;
 vec3 ray=player_center+vec3(.0,.531,.0)-crop_eye;
 float span=dot(ray,ray);
 if(span>87. || span<.0001)return .0;
 float size=length(axes[1]);
 if(human)return between(foot,1.616*size,ray,span,.322*size);
 return max(between(foot+axes[2]*.507,1.461*size,ray,span,.389*size),
     between(foot-axes[2]*.217,1.076*size,ray,span,.49*size));
}
void vertex(){
 vec3 x=VERTEX;
 // Instance channels have 11 significant bits on OpenGL. See
 // crowd.gd for the corresponding lossless packing of small integers.
 vec4 clock0=INSTANCE_CUSTOM;
 room=.0;
 int feet=0;
 bool barefoot=false;
 int stairs=0;
 float fade=fract(clock0.w)*2.;
 if(COLOR.a>=1024.){
  int high=int(clock0.w);
  clock0.w=float(high&255);
  clock0.xy+=vec2(float((high>>8)&1),float((high>>9)&1))*2048.;
  int sub=int(COLOR.a);
  clock0.xy+=vec2(float(sub&31),float((sub>>5)&31))*(1./32.);
  if(clock0.y<.0) stairs=int(round(-clock0.y*32.))-1;
  bool interior=COLOR.g<-.5;
  int high_pad=int(interior?-1.-COLOR.g:COLOR.g);
  barefoot=COLOR.b<-.5;
  if(barefoot)COLOR.b=-1.-COLOR.b;
  feet=int(COLOR.r)+(high_pad<<11)+((int(COLOR.b)&3)<<22);
  if(interior){
   room=-32.-float(feet>>12);
   feet=feet&4095;
  }
  fade=float(int(COLOR.b)>>2)/511.;
 }
 COLOR=CUSTOM0;
 kind=floor(COLOR.a*255.+.5);
 // The upper two bits distinguish elders, adolescents and children.
 // The same proportions persist into the inexpensive silhouettes.
 float stage=floor(kind*(1./64.));
 kind-=stage*64.;
 float id=floor(clock0.w);
 float blend=clock0.z;
 // A narrow band or uncovered hair, keyed to the same person
 // at every detail level. Collapse both edge bindings together.
 if(kind>38.5&&kind<40.5){
  // A complete pair collapses below each ankle. The skin beneath
  // the hide then meets the same bearing plane as the sole.
  if(barefoot)x=vec3(sign(x.x)*.086,.039,-.027);
  if(kind>39.5){
   kind=7.;
   UV.y=-UV.y-2.;
  }else kind=9.;
 }else if(barefoot&&abs(kind-1.)<.4&&x.y<.074){
  x.y=max(.0043,x.y-.00965*(1.-smoothstep(.023,.058,x.y)));
 }else if(kind>37.5)kind=.191;
 else if(kind>35.5){
  kind=kind>36.5?4.:35.;
  if(fract(.747887*id+.1863)<.614){
   x=vec3(0.,1.574,.0);
  }
 }
 if(abs(kind-13.)<.4){
  float t=game_time*1.813+id*1.719;
  float fall=1.-smoothstep(1.007,1.341,x.y);
  x.x+=fall*(.0061*sin(t+x.y*4.7)+.0033*sin(1.763*t));
  x.z-=fall*(.0044+.0043*sin(2.73*t+x.y*5.84));
 }
 // The nearby models share topology, but have individual jaw, cheek,
 // forehead, brow and lip profiles. Keep the eyes on their own centres.
 if(id<127.5&&x.y>1.386){
  vec4 seed=fract(vec4(id+.446)*vec4(.8737,.45469,.732199,.1657))-.5;
  if(stage>1.5)seed*=stage>2.5?.473:.71;
  float top=smoothstep(1.393,1.475,x.y);
  vec3 a=vec3(abs(x.x),x.y-1.552,x.z-.082);
  float face=smoothstep(-.028,.012,a.z);
  float jaw=1.-smoothstep(-.071,-.016,a.y);
  x.x*=1.+top*(.086*seed.x+jaw*.141*seed.y);
  x.y+=.016*top*jaw*seed.w;
  x.z+=.0074*top*seed.z;
  if(kind<2.5||abs(kind-10.)<.4){
   vec3 shape=fract(vec3(id+.431)*vec3(.593713,.151936,.38019))-.5;
   if(stage>1.5)shape*=stage>2.5?.517:.75;
   float cheek=face*(1.-smoothstep(.018,.039,abs(a.x-.041)))*(1.-smoothstep(.009,.036,abs(a.y+.029)));
   x.x+=sign(x.x)*cheek*.0067*shape.y;
   x.z+=cheek*.0071*shape.x;
   float width=face*(1.-smoothstep(.012,.027,a.x))*(1.-smoothstep(.008,.028,abs(a.y+.038)));
   x.x+=x.x*width*.236*shape.z;
   x.y+=.0037*shape.y*width;
   float mouth=face*(1.-smoothstep(.028,.042,a.x))*(1.-smoothstep(.006,.021,abs(a.y+.067)));
   x.x+=mouth*x.x*.176*shape.x;
   x.y+=mouth*(.00183*shape.z+.0014*shape.y*sign(x.x)*smoothstep(.0,.021,a.x));
   float fold=smoothstep(.007,.025,a.x)*(1.-smoothstep(.029,.044,a.x))*(1.-smoothstep(.005,.023,abs(a.y+.067)));
   x.y+=face*fold*(.00096+.00333*seed.z);
   x.z+=.0077*seed.y*smoothstep(.019,.044,a.z)*(1.-smoothstep(.007,.021,a.x))*(1.-smoothstep(.012,.037,abs(a.y+.036)));
   float eye=(1.-smoothstep(.011,.021,abs(a.x-.031)))*(1.-smoothstep(.005,.017,abs(a.y)))*smoothstep(-.004,.006,a.z);
   if(eye>.0){
    float t=mod(game_time+id*.641,3.14+fract(id*.123)*2.49);
    float blink=smoothstep(.0,.078,t)*(1.-smoothstep(.096,.193,t));
    float lid=1.5504+.0019*(a.x-.031)*43.;
    if(abs(kind-10.)<.4){
     x.y=mix(x.y,lid,blink*.967);
     x.z-=blink*.005;
    } else {
     x.y=mix(x.y,lid,blink*eye*.997);
     x.z+=.0012*blink*eye;
    }
   }
   // Small, irregular movements of the mouth and chin during speech.
   if((clock0.x>=talking.x&&clock0.x<talking.y)||(clock0.x>=talking.z&&clock0.x<talking.w)){
    float t=game_time+id;
    float speech=.36+.24*sin(21.*t)+.34*sin(13.16*t)+.137*cos(27.4*t);
    float jaw2=(1.-smoothstep(-.079,-.062,a.y))*(1.-smoothstep(.022,.046,a.x));
    x.y-=face*jaw2*speech*.0078;
    x.z+=face*fold*speech*.0022;
   }else if(clock0.x>=sung.x&&clock0.x<sung.y){
    // A common response with individual entrances and releases. The
    // second vowel needs less jaw extension than the open first one.
    float t=(sung.z-.079-.12*seed.z)*(1.+seed.x*.208);
    float open=smoothstep(.0,.104,t)*(1.-smoothstep(.272,.461,t));
    float end=smoothstep(.456,.536,t)*(1.-smoothstep(.782,1.074,t));
    float voiced=(open+.587*end)*(1.-blend);
    float lower=(1.-smoothstep(-.081,-.061,a.y))*(1.-smoothstep(.018,.058,a.x));
    x.y-=face*lower*voiced*.0117;
    x.z+=face*fold*voiced*.0024;
    x.x+=mouth*x.x*(end*.073-open*.047)*(1.-blend);
   }
  }
 }
 // The eyes, mouth and hair are scaled with the skull, after
 // expressions and before skinning. Keep texture coordinates in
 // the original pose, including the eyelid margins.
 if(stage>1.5){
  float young=stage>2.5?1.:.44;
  float size0=1.+.308*young;
  if(x.y>1.361){
   float influence=smoothstep(1.361,1.484,x.y);
   vec3 pivot=vec3(.0,1.515,.0);
   vec3 y=pivot+(x-pivot)*vec3(size0,1.+.273*young,1.+.215*young);
   y.y-=.007*young;
   // A shallower lower jaw and a fuller forehead.
   float chin=young*max(.0,1.544-x.y);
   y.y+=.129*chin;
   y.z-=.0055*young*smoothstep(.071,.114,x.z);
   y.x*=1.+.055*young*smoothstep(1.472,1.537,x.y)*(1.-smoothstep(1.558,1.627,x.y));
   x=mix(x,y,influence);
  }
  // Narrow the torso without changing sole and palm placement.
  x.x*=1.-.056*young*smoothstep(.431,.866,x.y)*(1.-smoothstep(1.364,1.435,x.y));
 }else if(stage>.5){
  float side=smoothstep(1.318,1.481,x.y);
  x.z+=side*.021;
  x.y-=side*(.0072+.063*x.z);
 }
 local=VERTEX;
 mat4 m=pose(clock0.x,UV2);
 if(blend>.001){
  m=m*(1.-blend)+pose(clock0.y,UV2)*blend;
 }
 VERTEX=(m*vec4(x,1.)).xyz;
 NORMAL=normalize((m*vec4(NORMAL,0.)).xyz);
 // Contact points follow the slope. Above the legs keep the trunk
 // balanced over the stance and let the head stay close to level.
 if(kind>.5&&MODEL_MATRIX[1].y>0.){
  vec3 up=vec3(MODEL_MATRIX[0].y,MODEL_MATRIX[1].y,MODEL_MATRIX[2].y);
  if(dot(up.xz,up.xz)>.000042){
   bool human=id<127.5;
   float flex=human?smoothstep(.142,.756,VERTEX.y):smoothstep(.93,1.438,VERTEX.y);
   float base_height=human?.227:.981;
   // Shortest rotation taking the surface normal onto the vertical.
   up=normalize(up);
   vec3 axis=vec3(up.z,0.,-up.x);
   vec3 lever=VERTEX-vec3(0.,base_height,0.);
   vec3 pivot=cross(axis,lever);
   vec3 turn=cross(axis,NORMAL);
   float h=1./(1.+up.y);
   VERTEX+=flex*(pivot+cross(axis,pivot)*h);
   NORMAL+=flex*(turn+cross(axis,turn)*h);
  }
 }
 // Adjust only the lower leg and foot. Keep the pose texture shared
 // between the crowd even where feet touch different stones.
 if((feet!=0 || clock0.y<.0) && x.y<.736){
  bool human=id<127.5;
  int leg=x.x>.0?1:0;
  if(!human && x.z<.0) leg+=2;
  int values=feet>>(6*leg);
  float lift=float(((values&63)^32)-32)/128.;
  if(human){
   float pitch=float((((values>>12)&63)^32)-32)/64.;
   lift+=pitch*(x.z-.046)*(1.-smoothstep(.114,.32,x.y));
  }
  // Transform world vertical through the orthogonal (scaled) axes.
  // Following a tilted local Y here could carry a pad over the lip.
  vec3 vertical=vec3(MODEL_MATRIX[0].y,MODEL_MATRIX[1].y,MODEL_MATRIX[2].y);
  vec3 length2=vec3(dot(MODEL_MATRIX[0].xyz,MODEL_MATRIX[0].xyz),
                    dot(MODEL_MATRIX[1].xyz,MODEL_MATRIX[1].xyz),
                    dot(MODEL_MATRIX[2].xyz,MODEL_MATRIX[2].xyz));
  if(!human && clock0.y<.0){
   float at=leg<2?.443:-.302;
   lift-=vertical.z*(x.z-at)*(1.-smoothstep(.084,.207,x.y));
  }
  float along=.0;
  if(stairs!=0){
   along=human?float((((stairs>>(8*leg))&255)^128)-128)/598.:float((((stairs>>(4*leg))&15)^8)-8)/45.;
  }
  float settle=1.-smoothstep(.119,.736,x.y);
  VERTEX.z+=along*settle;
  VERTEX+=(vertical/length2)*((lift-vertical.z*along)*settle);
 }
 wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	beam=radiance(wp);
 float variant=(id+.5)/256.;
 if(abs(kind-1.)<.4 && local.y>1.42){
  if(stage==1.)UV.x+=1.;
  if(stage>1.5)UV.x=-.4*(stage-1.);
 }
 dissolve=max(fade,cover_runner(MODEL_MATRIX[3].xyz,mat3(MODEL_MATRIX),CAMERA_POSITION_WORLD,id<127.5));
 vec2 layout0=kind>=27.5?cloth_type(kind,id):vec2(kind,0.);
 weave=vec2(layout0.y,variant);
 dye=textureLod(palette,vec2((layout0.x+.5)/32.,variant),0.).rgb;
 vec3 base=COLOR.rgb*cover(wp);
 fur2=kind>=27.5?base:textureLod(palette,vec2(17.5/32.,variant),0.).rgb;
 if(stage>.5 && stage<1.5 && (abs(kind-2.)<.5||abs(kind-13.)<.5)){
  float grey=.19+.43*fract(id*.377953+.843);
  float temple=smoothstep(.051,.079,abs(local.x))*(1.-smoothstep(1.567,1.618,local.y));
  float stripe=.85+.14*cos(276.*local.x-44.*local.y+22.*local.z);
  dye=mix(dye,vec3(.326,.309,.285),stripe*(grey+.25*temple));
 }
 dye*=base;
}
void fragment(){
 if(dissolve>.001 || length(VERTEX)<.51){
  float hash=fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));
  if(hash<max(dissolve,1.-smoothstep(.14,.51,length(VERTEX))))discard;
 }
 vec3 c=dye;
 float rough=.90;
 float spec=.239;
 float k=kind;
 vec3 world_n=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
 if(k>.071 && k<.387){
  vec2 p=vec2(local.x+local.z*.339,local.y+local.z*.828);
  vec3 grain=texture(surfaces,vec3(p*1.02,4.)).rgb;
  c*=.651+grain*1.047;
  rough=.797;
 }else if(k>27.5){
  float dist=length(VERTEX);
  if(dist<32.){
   vec3 sample0=texture(woven,vec3(UV,weave.x)).rgb;
   vec3 dark=textureLod(palette,vec2(28.5/32.,weave.y),0.).rgb;
   vec3 red=textureLod(palette,vec2(29.5/32.,weave.y),0.).rgb;
   vec3 straw=textureLod(palette,vec2(30.5/32.,weave.y),0.).rgb;
   vec3 stitched=dye*(1.-dot(sample0,vec3(1.)))+(dark*sample0.r+red*sample0.g+straw*sample0.b)*fur2;
   c=mix(c,stitched,1.-smoothstep(23.,32.,dist));
   if(dist<11.){
    vec2 tex=vec2(UV.x,local.y);
    float dyed=texture(cloud,tex*vec2(.564,.342)).g;
    float grain=texture(cloud,tex*vec2(.843,3.41)).g;
    float yarn=texture(cloud,tex*vec2(5.61,.386)).g;
    vec3 linen=texture(surfaces,vec3(tex*vec2(3.14,2.774),10.)).rgb;
    vec3 textile=vec3(.854+.125*dyed+.121*grain+.114*yarn)*mix(vec3(1.),linen*1.061,.398);
    c*=mix(textile,vec3(1.),smoothstep(7.,11.,dist));
   }
   float fuzz=1.-clamp(dot(NORMAL,VIEW),.0,1.);
   c+=sqrt(max(c,vec3(.0)))*.087*fuzz*fuzz;
  }
  rough=.949;
  spec=.187;
 }else if(abs(k-1.)<.4){
  float warm=1.-clamp(dot(NORMAL,VIEW),.0,1.);
  c*=vec3(1.+.038*warm,.971,.954);
  if(length(VERTEX)<6.8){
   vec2 uv=vec2(local.x+local.z*.427,local.y-.073*local.z);
   float pore=texture(cloud,uv*6.87).g-.5;
   float flesh=texture(cloud,uv*.58).g-.5;
   float fleck_sun=texture(cloud,uv*1.63).g;
   float detail=1.-smoothstep(3.5,6.8,length(VERTEX));
   float freck=smoothstep(.763,.941,fleck_sun)*smoothstep(.621,.815,pore+.5);
   c*=vec3(1.)+detail*(vec3(.078,.061,.057)*flesh+vec3(.057*pore-.124*freck));
   float knuckle=1.-smoothstep(.027,.12,abs(local.y-.779));
   c*=1.-.06*knuckle;
   if(local.y>1.427&&local.z>.053){
    vec3 face=vec3(abs(local.x),local.y-1.552,local.z-.082);
    // Follow the supraorbital ridge. The inward hairs are shorter
    // and nearly upright. Towards the temple they turn outwards.
    float j=fract(weave.y*179.313);
    float x=clamp((face.x-.0113)*21.88,.0,1.);
    float reach=smoothstep(.0095,.0163,face.x)*(1.-smoothstep(.048,.0575,face.x));
    float rise=.0117+.00293*sin(3.821*x-.295)+.00263*UV.y+.00327*(j-.5);
    float span=.00236*(1.-.67*x*x)*(.841+.44*j)*(1.11-.147*UV.y);
    float h=face.y-rise;
    vec2 direction=vec2(face.x-(.22+2.4*x)*h,face.y*.24);
    float stroke=texture(cloud,direction*vec2(7.35,1.4)).g;
    float hair=1.-smoothstep(span*.143,span*1.61,abs(h)+.00265*(stroke-.52));
    float filter0=1.-smoothstep(2.2,5.9,length(VERTEX));
    float youth=clamp(-UV.x,.0,.8);
    hair=mix(1.-smoothstep(span*.28,span*1.64,abs(h)),hair,filter0);
    c*=mix(vec3(1.),vec3(.183,.168,.173),hair*reach*(.83+.31*stroke)*detail*(1.-.186*youth));
    float weight=(h+.0023)*166.;
    c*=1.-.13*exp(-weight*weight)*reach*detail;
    // Lips have a softly defined contour and a lighter lower plane.
    float upper=.0709-.0082*UV.y+.00109*clamp(UV.x,.0,1.)-.0069*youth;
    float corner=smoothstep(.005,.022,face.x);
    float arc=face.y+upper-.00163*corner+.00047*cos(face.x*273.);
    float centre=1.-smoothstep(.015,.027,face.x);
    float vertical=1.-smoothstep(.00349,.00836,abs(arc)+.00276*corner);
    float mouth=centre*vertical*smoothstep(.003,.014,face.z)*filter0;
    c*=mix(vec3(1.),vec3(.936,.842,.908),mouth*(.721+.608*smoothstep(-.003,.003,arc)));
    // The lower eyelid casts a short soft line across the cheek.
    // Fine folds at the temple and mouth deepen on older faces.
    if(filter0>.0){
     float wear=clamp(.81*UV.x+.49*fract(weave.y*55.61)-.131,.0,1.);
     float senior=smoothstep(1.46,1.91,UV.x);
     wear+=.915*senior;
     float dx=face.x-.031;
     float dy=face.y+.001;
     float eye_span=1.-smoothstep(.0084,.0167,abs(dx));
     float crease=abs(dy+.0092+.0013*wear-18.3*dx*dx+.153*dx);
     float under=eye_span*(1.-smoothstep(.00013,.00158,crease));
     float reach0=smoothstep(.0101,.014,dx)*(1.-smoothstep(.018,.029,dx));
     vec3 lines=abs(dy+vec3(.002,.0039,.0069)+vec3(-.25,.138,.57)*(dx-.014));
     float fan=reach0*(.69+.463*stroke)*(1.-smoothstep(.000026,.00106,min(lines.x,min(lines.y,lines.z))));
     float edge0=smoothstep(-.086,-.07,face.y)*(1.-smoothstep(-.061,-.03,face.y));
     float side=abs(face.x-.0265+.32*(face.y+upper)+.00066*sin(face.y*176.));
     float curve=edge0*(1.-smoothstep(.00018,.00263,side));
     float top0=1.-smoothstep(.026,.047,face.x);
     vec2 ridges=abs(face.y-vec2(.0215,.0255)-.00124*sin(face.x*125.3+1.1));
     float ridge=top0*(1.-smoothstep(.000024,.00117,min(ridges.x,ridges.y)));
     float soft=1.-smoothstep(.00041,.00168,fwidth(face.y));
     c*=1.-filter0*soft*((.03+.112*wear)*under+wear*(.108*fan+.092*curve+.071*ridge));
     float band=abs(dy+.0142-11.*dx*dx+.12*dx);
     float fold0=eye_span*(1.-smoothstep(.00035,.00172,band));
     float eye0=1.-smoothstep(.003,.019,abs(dy+.006));
     c*=1.-filter0*senior*(.094*fold0+.098*eye0*eye_span+.089*curve);
     c*=1.-filter0*wear*vec3(.031,.052,.069)*smoothstep(.581,.846,fleck_sun);
    }
   }
  }
  rough=.771;
  spec=.209;
 }else if(abs(k-2.)<.5||abs(k-13.)<.5){
  vec2 strands=vec2(local.x+.451*local.z,local.y)*vec2(13.87,.672);
  if(UV.y<=1.00012&&UV.x>=.0&&UV.x<=1.){
   float wave=.0047*sin(UV.x*61.+4.73*UV.y)+.0094*cos(31.43*UV.x-1.73*UV.y);
   strands=vec2((UV.x+wave)*5.,UV.y*.295);
  }
  float grain=texture(cloud,strands).g;
  float thread=texture(cloud,strands*vec2(3.471,.632)).g;
  c*=.49+.81*grain+.447*thread;
  float silver=smoothstep(.958,1.,fract(weave.y*136.411));
  c+=.073*silver*(.781+.873*grain);
  spec=.274;
  rough=.599;
 }else if(abs(k-6.)<.4||abs(k-23.)<.4){
  if(length(VERTEX)<30.)c*=texture(surfaces,vec3(UV,9.)).rgb;
  else c*=vec3(.654,.294,.212);
 }else if(abs(k-7.)<.4&&UV.y< -1.){
  // Two colours wound together. Attenuate the fine strands before
  // they become sub-pixel. Alternate turns use a darker binding.
  float t=-UV.y-2.;
  float n=floor(t+.004);
  vec3 red=textureLod(palette,vec2(21.5/32.,weave.y),0.).rgb;
  vec3 straw=textureLod(palette,vec2(30.5/32.,weave.y),0.).rgb;
  vec3 deep=textureLod(palette,vec2(28.5/32.,weave.y),0.).rgb;
  vec3 a=n<.5?red:(n<1.5?c:deep);
  vec3 b=n<.5?straw:(n<1.5?deep:straw);
  float turn=UV.x*65.+t;
  float lane=cos(6.2831853*turn);
  float twist=cos(37.699112*turn);
  float width0=fwidth(turn);
  float wrap=mix(.216,smoothstep(.37,.89,lane),1.-smoothstep(.119,.51,width0));
  c=mix(a,b,wrap)*(.859+.117*twist*(1.-smoothstep(.023,.171,width0)));
  c+=sqrt(max(c,vec3(.0)))*(.112*(1.-max(.0,dot(VIEW,NORMAL))));
  spec=.168;
 }else if(abs(k-8.)<.4){
  METALLIC=.459;
  spec=.353;
  rough=.414;
 }else if(abs(k-10.)<.4){
  // Corneal glints and a limbal rim. A brief shift of attention is
  // shared by both eyes, with a small inward convergence.
  float tick=game_time+weave.y*159.28;
  float scan=smoothstep(.33,.61,sin(1.681*tick)+.331*sin(2.11*tick));
  vec2 base=vec2(sign(local.x)*.03097,1.55074);
  vec2 gaze=vec2(sin(tick*1.259),.43*sin(tick*.78))*(.0002+.00112*scan);
  vec2 iris=(local.xy-base-gaze)*166.66667;
  float d=length(iris);
  float aa=clamp(fwidth(d)*.53,.044,.491);
  float irisShade=.12*fract(weave.y*417.);
  float depth=.52+.47*smoothstep(.04,1.13,d);
  vec3 pigment=vec3(.231+irisShade,.125+.61*irisShade,.068+.28*irisShade);
  pigment*=depth*(1.-.60*smoothstep(.76,1.,d));
  pigment=mix(vec3(.019,.014,.013),pigment,smoothstep(.427-aa,.427+aa,d));
  vec3 sclera=vec3(.603,.549,.486);
  sclera*=.964-.32*smoothstep(1.13,2.15,d);
  c*=mix(pigment,sclera,smoothstep(.96-aa,1.+aa,d));
  float shadow=1.-.38*smoothstep(.017,.71,iris.y);
  c*=shadow;
  float spot=length(iris-vec2(-.277,.234));
  c+=vec3(.56,.63,.685)*(1.-smoothstep(.035,.152+aa,spot))*(1.-smoothstep(.16,.43,aa));
  // The thin band visible at the end of a blink belongs in shadow.
  float id=floor(weave.y*256.);
  float at=mod(game_time+id*.641,3.14+fract(id*.123)*2.49);
  float closed=smoothstep(.043,.079,at)*(1.-smoothstep(.096,.15,at));
  c*=1.-.936*closed;
  spec=.251;
  rough=.28;
 }else if(abs(k-19.)<.4){
  spec=.388;
  rough=.431;
 }else if(k>=15.5){
  if(k<16.5){
   vec2 p=vec2(local.z+local.x*.36,local.y);
   float fleck=texture(cloud,p*.46).r;
   c=mix(c,fur2*COLOR.rgb,smoothstep(.57,.66,fleck));
   c*=.825+.346*texture(cloud,p*vec2(5.,1.33)).g;
  }
 }else if(k>2.5&&length(VERTEX)<12.){
  vec2 p=vec2(local.x+local.z*.461,local.y+.181*local.z);
  c*=texture(surfaces,vec3(p*2.37,10.)).rgb*1.076;
 }
 c*=clamp(.946+.123*dot(vec3(.39,.71,.486),world_n),.76,1.05);
 c*=.71+.29*smoothstep(.015,.157,local.y);
 gate_transmission=1.;
 float wet=rain;
 if(room< -31.5){
  float direct;
  float reflected;
  c=room_light(room,c,wp,world_n,.0,direct,reflected);
  gate_transmission=direct;
  EMISSION=c*reflected*.926*vec3(.931,.952,1.);
  wet=.0;
 }
 ALBEDO=c*(1.-.22*wet);
 ROUGHNESS=rough-.184*wet;
 SPECULAR=spec;
}
