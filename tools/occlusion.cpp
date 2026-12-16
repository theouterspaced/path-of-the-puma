// Cosine-weighted solid angle obscured by a stationary furnishing,
// integrated over the upper hemisphere as viewed from each floor point.
// Build time only. The shipped game reads the completed field.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
struct Sample { double x,y,z; };
struct Point { float x,z; };
inline float edge(Point a,Point b,Point p) {
 return (b.x-a.x)*(p.z-a.z)-(b.z-a.z)*(p.x-a.x);
}
inline void cover(std::vector<uint8_t>& mask,int size,Point a,Point b,Point c) {
 float area=edge(a,b,c);
 if (std::abs(area)<1.e-8f)return;
 if (area<0)std::swap(b,c);
 int x0=std::max(0,(int)std::ceil(std::min({a.x,b.x,c.x})));
 int x1=std::min(size-1,(int)std::floor(std::max({a.x,b.x,c.x})));
 if (x0>x1)return;
 int z0=std::max(0,(int)std::ceil(std::min({a.z,b.z,c.z})));
 int z1=std::min(size-1,(int)std::floor(std::max({a.z,b.z,c.z})));
 for (int z=z0;z<=z1;z++) {
  auto *row=mask.data()+z*size;
  for (int x=x0;x<=x1;x++) {
   if (row[x])continue;
   Point p={float(x),float(z)};
   if (edge(a,b,p)>=-1.e-6f && edge(b,c,p)>=-1.e-6f && edge(c,a,p)>=-1.e-6f)row[x]=1;
  }
 }
}
}
// The input triangles are cut at the floor before the projection, so even
// a low ray does not catch the portion of a jar embedded in soft earth.
extern "C" void footprint(const double *positions,int count,int size,int samples,
 double width,double depth,float *field) {
 std::vector<Sample> verts(count);
 for (int k=0;k<count;k++)
  verts[k]=Sample{positions[3*k],positions[3*k+1],positions[3*k+2]};
 const double sx=(size-1)/width,sz=(size-1)/depth,mid=(size-1)*.5;
 #pragma omp parallel
 {
  std::vector<uint8_t> mask(size*size);
  std::vector<int> sum(size*size,0);
  #pragma omp for schedule(static)
  for (int j=0;j<samples;j++) {
   std::fill(mask.begin(),mask.end(),0);
   const double t=(double(j)+.5)/samples;
   const double spread=std::sqrt(t/(1.-t)),az=j*2.399963229728653;
   const double dx=spread*std::cos(az),dz=spread*std::sin(az);
   auto project=[&](Sample v) -> Point {
    return Point{float(mid+(v.x-v.y*dx)*sx),float(mid+(v.z-v.y*dz)*sz)};
   };
   for (int k=0;k<count;k+=3)
    cover(mask,size,project(verts[k]),project(verts[k+1]),project(verts[k+2]));
   for (int i=0;i<size*size;i++)sum[i]+=mask[i];
  }
  #pragma omp critical
  for (int i=0;i<size*size;i++)field[i]+=float(sum[i]);
 }
 for (int i=0;i<size*size;i++)field[i]/=float(samples);
}
