#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <queue>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
int W,H,K; // dimensions and palette size (including background)
struct Span{short y,a,b;};
struct Cand {short x1,y1,x2,y2;uint8_t w,c; int first,n,penalty;};
vector<Cand> cs; vector<Span> spans;
vector<uint16_t> cost;
vector<int> cp,rp,err;
vector<uint8_t> state,detail_mask;
unordered_set<uint64_t> seen;
double minL=5.0;
void add(int a,int b,int c,int d,int w,int col){
 if(a>c||(a==c&&b>d)){swap(a,c);swap(b,d);}
 double dx=c-a,dy=d-b,ls=dx*dx+dy*dy;double midpointx=(a+c)*0.5, midpointy=(b+d)*0.5;
 bool detail=detail_mask[int(midpointy)*W+int(midpointx)]!=0;
 double required=detail?minL:5.5;
 if(ls<required*required)return;
 uint64_t key=((((((uint64_t)a*1024+b)*1024+c)*1024+d)*16+w)*16+col);
 if(!seen.insert(key).second)return;
 double r=1.5*w;
 // stay inside the padded target raster, preserving the whole image
 if(min(a,c)-r<0 || max(a,c)+r>W-1 || min(b,d)-r<0 || max(b,d)+r>H-1)return;
 // measured backing diameter roughly 3*w
 Cand v{(short)a,(short)b,(short)c,(short)d,(uint8_t)w,(uint8_t)col,(int)spans.size(),0,0};
 int ini=0,maxgain=0;
 // rasterize independent round-capped line by distance to segment
 for(int y=max(0,(int)floor(min(b,d)-r));y<=min(H-1,(int)ceil(max(b,d)+r));++y){
   int lo=W,hi=-1;
   // bounding interval obtained by intersecting thick strip with this row
   int l=max(0,(int)floor(a-r)),h=min(W-1,(int)ceil(c+r));
   if(abs(dy)>0.01){
    // segment center may be r*sqrt(ls)/abs(dy) from line at this y
    double center=a+(y-b)*dx/dy,ext=r*sqrt(ls)/abs(dy)+1;
    l=max(l,(int)floor(center-ext)); h=min(h,(int)ceil(center+ext));
   }
   for(int x=l;x<=h;x++){
    double t=clamp(((x-a)*dx+(y-b)*dy)/ls,0.0,1.0);
    double ex=x-a-t*dx,ey=y-b-t*dy;
    if(ex*ex+ey*ey<=r*r+1e-8){lo=min(lo,x);hi=x;}
   }
   if(hi<lo)continue;
   spans.push_back({(short)y,(short)lo,(short)(hi+1)});
   v.penalty+=cp[(col*H+y)*(W+1)+hi+1]-cp[(col*H+y)*(W+1)+lo];
   ini+=cp[((K-1)*H+y)*(W+1)+hi+1]-cp[((K-1)*H+y)*(W+1)+lo];
 }
 v.n=spans.size()-v.first;
 if(v.n&&ini-v.penalty>2)cs.push_back(v);else spans.resize(v.first);
}
void generate(int w,int col,int variant){
 string s="m"+to_string(w)+"_"+to_string(col)+"_"+to_string(variant)+".bin";
 ifstream f(s,ios::binary); vector<uint8_t> m(W*H);if(!f.read((char*)m.data(),m.size())) {cerr<<"Missing mask "<<s<<endl;exit(6);}
 int step=max(1,(int)floor(w*0.65));
 // horizontal, vertical plus 8 diagonal / shallow orientations
 for(int tr=0;tr<2;tr++)for(double slope : {0.0,0.41421356237,-0.41421356237,1.0,-1.0,0.2,-0.2}){
  if(tr&&abs(slope)==1)continue;
  int A=tr?H:W,B=tr?W:H;
  int low=(int)floor(min(0.,-slope*(A-1)))-1, high=(int)ceil(max(0.,-slope*(A-1)))+B;
  for(int offset=low;offset<=high;offset+=step){
   int start=-1,last=-1;auto pt=[&](int u){int v=offset+(int)round(slope*u);return tr?pair<int,int>{v,u}:pair<int,int>{u,v};};
   auto finish=[&](){
    if(start>=0&&last-start>=2){
     auto emit=[&](int p,int q){auto [x,y]=pt(p);auto [xx,yy]=pt(q);add(x,y,xx,yy,w,col);};
     emit(start,last);
     // subsegments for long heterogeneous runs
     int ll=last-start;
     for(int chunk: {max(10,w*4),max(20,w*8)}){
      if(ll>chunk*1.4)for(int p=start;p<last-4;p+=max(4,chunk*3/4)){int q=min(last,p+chunk);emit(p,q);}
     }
    }
    start=-1;
   };
   for(int u=0;u<A;u++){
    auto [x,y]=pt(u);
    if(x>=0&&x<W&&y>=0&&y<H&&m[y*W+x]){if(start<0)start=u;last=u;}
    else finish();
   }finish();
  }
 }
}
int gain(int id){auto &v=cs[id];int a=-v.penalty;for(int i=v.first;i<v.first+v.n;i++){auto &s=spans[i];a+=rp[s.y*(W+1)+s.b]-rp[s.y*(W+1)+s.a];}return a;}
void row(int y){int *p=&rp[y*(W+1)],*e=&err[y*W];p[0]=0;for(int x=0;x<W;x++)p[x+1]=p[x]+e[x];}
void apply(int id){auto &v=cs[id];for(int i=v.first;i<v.first+v.n;i++){auto &s=spans[i];for(int x=s.a;x<s.b;x++){int pos=s.y*W+x;state[pos]=v.c;err[pos]=cost[pos*K+v.c];}row(s.y);}}
int main(int argc,char**argv){
 if(argc!=4) return 2;
 W=atoi(argv[1]);H=atoi(argv[2]);K=atoi(argv[3]);minL=2.5;const int budget=2995;
 if(W<4||W>1023||H<4||H>1023||K<2||K>9)return 3;
 cost.resize(W*H*K);cp.resize(K*H*(W+1));rp.resize(H*(W+1));err.resize(W*H);
 state.assign(W*H,K-1);detail_mask.resize(W*H);
 ifstream dm("detail.bin",ios::binary);if(!dm.read((char*)detail_mask.data(),detail_mask.size()))return 4;
 ifstream f("cost.bin",ios::binary);if(!f.read((char*)cost.data(),cost.size()*sizeof(uint16_t)))return 5;
 for(int y=0;y<H;y++){
  for(int c=0;c<K;c++)for(int x=0;x<W;x++)cp[(c*H+y)*(W+1)+x+1]=cp[(c*H+y)*(W+1)+x]+cost[(y*W+x)*K+c];
  for(int x=0;x<W;x++)err[y*W+x]=cost[(y*W+x)*K+K-1];row(y);
 }
 for(int w=10;w>=1;w--){for(int c=0;c<K-1;c++)for(int v=0;v<2;v++)generate(w,c,v);cerr<<"w"<<w<<" candidates "<<cs.size()<<" spans "<<spans.size()<<endl;}
 ofstream out("selected.csv");
 out<<"x1,y1,x2,y2,width,color,gain\n";
 vector<int> selected;
 // periodic rebuild handles score increases after cross-color overpaint
 for(int start=0;start<budget;){
  priority_queue<pair<int,int>> q;
  for(int i=0;i<(int)cs.size();i++){int g=gain(i);if(g>0)q.emplace(g,i);}
  int stop=min(budget,start+100),previous=start;
  while(start<stop&&!q.empty()){
   auto [old,i]=q.top();q.pop();int g=gain(i);
   if(g<=0)continue;
   if(!q.empty()&&g<q.top().first){q.emplace(g,i);continue;}
   auto &v=cs[i];apply(i);out<<v.x1<<","<<v.y1<<","<<v.x2<<","<<v.y2<<","<<int(v.w)<<","<<int(v.c)<<","<<g<<"\n";selected.push_back(i);start++;
  }
  long long E=accumulate(err.begin(),err.end(),0LL);
  cerr<<start<<" strokes error "<<E<<" queue "<<q.size()<<endl;
  if(previous==start)break;
 }
 ofstream s("state.bin",ios::binary);s.write((char*)state.data(),state.size()); 
}
