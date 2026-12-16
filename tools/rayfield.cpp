// Offline light field compiler. No native extension is loaded by the game.
// Rasterize the very triangles in skyline.dat before measuring the first
// line of sight to a source above the far hills.
#include <algorithm>
#include <cmath>
#include <vector>

extern "C" void raster(int side, float* table, double pitch,
                       const float* vertex, int count, const unsigned* index) {
    const int centre = side / 2;
    for (int k = 0; k < count; k += 3) {
        const float* a = vertex + index[k] * 3;
        const float* b = vertex + index[k+1] * 3;
        const float* c = vertex + index[k+2] * 3;
        const double x0=a[0]/pitch, z0=a[2]/pitch;
        const double x1=b[0]/pitch, z1=b[2]/pitch;
        const double x2=c[0]/pitch, z2=c[2]/pitch;
        const int xa=std::max(-centre,(int)std::ceil(std::min({x0,x1,x2})));
        const int xb=std::min(centre,(int)std::floor(std::max({x0,x1,x2})));
        const int za=std::max(-centre,(int)std::ceil(std::min({z0,z1,z2})));
        const int zb=std::min(centre,(int)std::floor(std::max({z0,z1,z2})));
        if (xb<xa || zb<za) continue;
        const double det=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0);
        if (std::abs(det)<1.e-10) continue;   // vertical seam skirts
        for (int z=za;z<=zb;++z) {
            float* dst=table+(z+centre)*side+centre;
            for (int x=xa;x<=xb;++x) {
                double u=((x-x0)*(z2-z0)-(z-z0)*(x2-x0))/det;
                double v=((z-z0)*(x1-x0)-(x-x0)*(z1-z0))/det;
                if (u>=-1.e-8 && v>=-1.e-8 && u+v<=1.00000001)
                    dst[x]=float(a[1]+u*(b[1]-a[1])+v*(c[1]-a[1]));
            }
        }
    }
}

namespace {
constexpr int N=361;
constexpr int N2=N*N;
struct Azimuth {
    const float* raster;
    int stride;
    float inverse;
    int x[N], z[N];
    float fx[N], fz[N];
    Azimuth(const float* samples,int n,float k,float dx,float dz,float d,float spacing,float x_offset,float z_offset):
        raster(samples),stride(n),inverse(1.f/d) {
        for (int i=0;i<N;++i) {
            float h=float(i-N/2)*spacing;
            float a=(h+x_offset+d*dx)/k+n/2, b=(h+z_offset+d*dz)/k+n/2;
            a=std::clamp(a,.0f,float(n-1)-.001f);
            b=std::clamp(b,.0f,float(n-1)-.001f);
            x[i]=(int)a; fx[i]=a-x[i];
            z[i]=(int)b; fz[i]=b-z[i];
        }
    }
};
}
extern "C" void cast(float* layers,const float* origin,int distant,
                     const float* samples,int side,int pitch,
                     int trials,const float* steps,float dx,float dz,float x_offset,float z_offset) {
    std::vector<Azimuth> rays;
    rays.reserve(trials);
    for (int s=0;s<trials;++s)
        rays.emplace_back(samples,side,float(pitch),dx,dz,steps[s],distant?56.f:8.f,x_offset,z_offset);
    for (int y=0;y<N;++y) {
        int offset=y*N;
        const float* base=origin+offset;
        float* low=layers+offset;
        float* mid=low+N2, *high=mid+N2, *far=high+N2;
        for (const Azimuth& r:rays) {
            const float* line=r.raster+r.z[y]*r.stride;
            const float* next=line+r.stride;
            const float f=r.fz[y];
            const float scale=r.inverse;
            for (int i=0;i<N;++i) {
                const int x=r.x[i];
                float a=line[x]+(line[x+1]-line[x])*r.fx[i];
                float b=next[x]+(next[x+1]-next[x])*r.fx[i];
                float rise=(a+(b-a)*f-base[i]-.06f)*scale;
                if (distant) {
                    far[i]=std::max(rise,far[i]);
                } else {
                    low[i]=std::max(rise,low[i]);
                    mid[i]=std::max(rise-2.15f*scale,mid[i]);
                    high[i]=std::max(rise-12.f*scale,high[i]);
                }
            }
        }
    }
}

// The outer skyline is a sparse triangle mesh. In a chosen bearing,
// project its edges on a transverse strip and put them into bins.
// The same maximum-slope test works for the exposed parts of the
// eastern and western cordilleras. A distant ray never steps across
// a narrow ridge because the intersections are calculated directly.
namespace {
struct Section {
    float low, high, along, base, da, db;
};
constexpr float bend=3.f/(7.f*6371000.f);
}
extern "C" void skyline(float* layers,const float* origin,int coarse,
                        const float* vertices,int count,const unsigned* edges,
                        float dx,float dz,float x_offset,float z_offset) {
    constexpr int bins=1024;
    const float span=coarse?14720.f:2080.f;
    const float step=coarse?56.f:8.f;
    const float factor=bins*.5f/span;
    std::vector<std::vector<Section>> group(bins);
    auto id=[factor](float y){return std::clamp(int(y*factor+bins/2),0,bins-1);};
    for (int j=0;j<count;j+=2) {
        auto a=vertices+3*edges[j],b=vertices+3*edges[j+1];
        float t0=a[2]*dx-a[0]*dz,t1=b[2]*dx-b[0]*dz;
        if (t0>t1){std::swap(t0,t1);std::swap(a,b);}
        if (t0>span || t1 < -span || t1-t0<.00001f)continue;
        float u0=dx*a[0]+dz*a[2],u1=dx*b[0]+dz*b[2];
        if(std::min(u0,u1)<span)continue;
        float s=1.f/(t1-t0);
        Section e{t0,t1,u0,a[1],(u1-u0)*s,(b[1]-a[1])*s};
        int hi=id(t1);
        for(int k=id(t0);k<=hi;++k)group[k].push_back(e);
    }
    for (int j=0;j<N;++j) {
        float z=float(j-N/2)*step+z_offset;
        for (int i=0;i<N;++i) {
            float x=float(i-N/2)*step+x_offset;
            int at=j*N+i;
            float t=z*dx-x*dz;
            const auto& list=group[id(t)];
            if (list.empty())continue;
            float u=x*dx+z*dz;
            float y=origin[at]+.06f;
            float low=layers[at+(coarse?3*N2:0)];
            float mid=layers[at+N2],high=layers[at+2*N2];
            for(auto& e:list) {
                if(t<e.low || t>e.high)continue;
                float p=t-e.low;
                float r=e.along+p*e.da-u;
                float h=e.base+p*e.db-y;
                float k=1.f/r;
                float rise=h*k-r*bend;
                low=std::max(rise,low);
                if (!coarse) {
                    mid=std::max(rise-2.15f*k,mid);
                    high=std::max(rise-12.f*k,high);
                }
            }
            if (coarse)layers[at+3*N2]=low;
            else {
                layers[at]=low;
                layers[at+N2]=mid;
                layers[at+2*N2]=high;
            }
        }
    }
}
