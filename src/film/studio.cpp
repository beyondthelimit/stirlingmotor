using uint8_t=unsigned char;
using uint32_t=unsigned int;
extern "C" int _fltused=0;
template<class T> T min(T a,T b){return a<b?a:b;}
template<class T> T max(T a,T b){return a>b?a:b;}
float floorf(float a){return (float)(int)a-(a<(int)a);}
float ceilf(float a){return -floorf(-a);}
float sqrtf(float a){float x=1;for(int i=0;i<10;i++)x=(x+a/x)*.5f;return x;}
float powf(float a,int n){float r=1;for(int i=0;i<n;++i)r*=a;return r;}
float expf(float a){return powf(max(0.f,1+a/256),256);}
struct Vec {float x,y,z,u,v;};
struct Face {int a,b,c; uint32_t col;};
struct Shade{float diff,spec;};
constexpr int W=3840,H=2160;
static Shade lut[65536];
static bool ready=false;
float sq(float a){return a*a;}
void init(){
 for(int i=0;i<65536;i++){
  float x=((i&255)-127.5f)/127.5f,y=((i>>8)-127.5f)/127.5f,z=sqrtf(max(0.f,1-x*x-y*y));
  float a=2*y*z,b=2*x*z;
  float sheen=expf(-sq((a-.49f)*6))+.74f*expf(-sq((b-.83f)*7))+.86f*expf(-sq((b+.92f)*6));
  float rim=powf(1-z,3.f),spec=powf(max(0.f,-.46f*x+.48f*y+.745f*z),38.f);
  lut[i]={.71f+.32f*y-.14f*x+.10f*z+.22f*sheen-.26f*expf(-sq((a+.37f)*4.5f)),26*sheen+100*spec+45*rim};
 }
 ready=true;
}
struct Pix{float z;uint32_t c;};
static Pix buf[W*H];
inline int cap(float x){return min(255,(int)x);}
extern "C" __declspec(dllexport) void render(uint8_t* out,const Vec* v, const Face* fs,int n){
 if(!ready)init();
 for(int i=0;i<W*H;++i)buf[i]={-9999,0};
 for(int j=0;j<n;j++){
  const Face &f=fs[j];if(!f.col)continue;
  const Vec &p=v[f.a],&q=v[f.b],&r=v[f.c];
  float ax=q.x-p.x,ay=q.y-p.y,bx=r.x-p.x,by=r.y-p.y;
  float d=ax*by-bx*ay;
  if(d>=-.00001f)continue;
  int l=max(0,(int)ceilf(min(p.x,min(q.x,r.x)))),rt=min(W-1,(int)floorf(max(p.x,max(q.x,r.x))));
  int t=max(0,(int)ceilf(min(p.y,min(q.y,r.y)))),bt=min(H-1,(int)floorf(max(p.y,max(q.y,r.y))));
  if(rt<l||bt<t)continue;
  float ua=by/d,ub=-ay/d,va=-bx/d,vb=ax/d;
  float red=f.col>>16,green=f.col>>8&255,blue=f.col&255;
  for(int y=t;y<=bt;++y){
   float k=(y-p.y)*va,m=(y-p.y)*vb;
   Pix* row=&buf[y*W];
   for(int x=l;x<=rt;++x){
    float a=(x-p.x)*ua+k,b=(x-p.x)*ub+m;
    if(a<-.000015f||b<-.000015f||a+b>1.000015f)continue;
    float z=p.z+(q.z-p.z)*a+(r.z-p.z)*b;
    if(z<=row[x].z)continue;
    int u=int(p.u+(q.u-p.u)*a+(r.u-p.u)*b),w=int(p.v+(q.v-p.v)*a+(r.v-p.v)*b);
    auto h=lut[(w<<8)+u];
    row[x]={z,uint32_t((cap(red*h.diff+h.spec)<<16)|(cap(green*h.diff+h.spec)<<8)|cap(blue*h.diff+h.spec))};
   }
  }
 }
 for(int y=0;y<H;y+=2)for(int x=0;x<W;x+=2){
  int i=y*W+x;
  if(!buf[i].c&&!buf[i+1].c&&!buf[i+W].c&&!buf[i+W+1].c)continue;
  auto o=out+y*W+x*2;
  float rr=0,gg=0,bb=0;
  const int offsets[]={0,1,W,W+1};
  for(int e:offsets){
   auto p=&buf[i+e];auto c=p->c;
   if(!c){rr+=o[2];gg+=o[1];bb+=o[0];continue;}
   float ao=1;
   if(x>34&&y>34&&x<W-34&&y<H-34){
    const int taps[]={-3,3,3*W,-3*W,-11*W-11,11*W+11,-11*W+11,11*W-11,31,-31,31*W,-31*W};
    for(int k:taps){
     float dz=p[k].z-p->z;
     if(dz>1.6f&&dz<50)ao-=.049f;
    }
    if(p[-1].z+2<p->z||p[1].z+2<p->z||p[-W].z+2<p->z||p[W].z+2<p->z)ao+=.21f;
   }
   rr+=(c>>16)*ao;gg+=((c>>8)&255)*ao;bb+=(c&255)*ao;
  }
  o[0]=cap(.25f*bb);o[1]=cap(.25f*gg);o[2]=cap(.25f*rr);
 }
}
