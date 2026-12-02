// Experimental V5: reuse frozen V4 masks, segment candidates and weighted error.
// Add open polyline footprints; select by gain / sqrt(vertex cost) on one board.
// No production changes, no claim of live CHALK equivalence.
#define main frozen_v4_main
#include "../independent_v4_transfer/optimizer.cpp"
#undef main
#include <map>
#include <unordered_map>
#include <sstream>
using Vertex=pair<int,int>;
unordered_map<int,vector<Vertex>> curves;
const int VERTEX_BUDGET=5990;
int vertices(int id){auto it=curves.find(id);return it==curves.end()?2:int(it->second.size());}
void add_curve(const vector<Vertex>&p,int w,int col){
 if(p.size()<3||p.size()>128||p.front()==p.back()||w<1||w>10||col<0||col>=K-1)return;
 double r=1.5*w;
 for(auto [x,y]:p)if(x-r<0||x+r>W-1||y-r<0||y+r>H-1)return;
 vector<vector<pair<int,int>>> rows(H);
 for(size_t j=1;j<p.size();j++){
  auto [a,b]=p[j-1];auto [c,d]=p[j];
  if(a>c){swap(a,c);swap(b,d);}
  double dx=c-a,dy=d-b,ls=dx*dx+dy*dy;
  if(ls<=0)return;
  for(int y=max(0,(int)floor(min(b,d)-r));y<=min(H-1,(int)ceil(max(b,d)+r));++y){
   int l=max(0,(int)floor(a-r)),h=min(W-1,(int)ceil(c+r)),lo=W,hi=-1;
   if(abs(dy)>0.01){
    double center=a+(y-b)*dx/dy,ext=r*sqrt(ls)/abs(dy)+1;
    l=max(l,(int)floor(center-ext));h=min(h,(int)ceil(center+ext));
   }
   for(int x=l;x<=h;x++){
    double t=clamp(((x-a)*dx+(y-b)*dy)/ls,0.0,1.0),ex=x-a-t*dx,ey=y-b-t*dy;
    if(ex*ex+ey*ey<=r*r+1e-8){lo=min(lo,x);hi=x;}
   }
   if(hi>=lo)rows[y].emplace_back(lo,hi+1);
  }
 }
 Cand v{(short)p.front().first,(short)p.front().second,(short)p.back().first,(short)p.back().second,(uint8_t)w,(uint8_t)col,(int)spans.size(),0,0};
 int ini=0;
 auto emit=[&](int y,int lo,int hi){
  spans.push_back({(short)y,(short)lo,(short)hi});
  v.penalty+=cp[(col*H+y)*(W+1)+hi]-cp[(col*H+y)*(W+1)+lo];
  ini+=cp[((K-1)*H+y)*(W+1)+hi]-cp[((K-1)*H+y)*(W+1)+lo];
 };
 for(int y=0;y<H;y++){
  auto &a=rows[y];if(a.empty())continue;sort(a.begin(),a.end());
  int l=a[0].first,h=a[0].second;
  for(auto [lo,hi]:a)if(lo<=h)h=max(h,hi);else{emit(y,l,h);l=lo;h=hi;}
  emit(y,l,h);
 }
 v.n=spans.size()-v.first;
 if(v.n&&ini-v.penalty>2){curves.emplace((int)cs.size(),p);cs.push_back(v);}
 else spans.resize(v.first);
}
int64_t priority(int id,int g){
 // Straight lines have exactly the original relative ranking; sublinear cost
 // gives long curved strokes a chance to win without spending vertices for free.
 return (int64_t)g*1048576/(int64_t)round(1024*sqrt(vertices(id)/2.0));
}
int main(int argc,char**argv){
 if(argc!=4)return 2;
 W=atoi(argv[1]);H=atoi(argv[2]);K=atoi(argv[3]);minL=2.5;
 if(W<4||W>1023||H<4||H>1023||K<2||K>9)return 3;
 cost.resize(W*H*K);cp.resize(K*H*(W+1));rp.resize(H*(W+1));err.resize(W*H);
 state.assign(W*H,K-1);detail_mask.resize(W*H);
 ifstream dm("detail.bin",ios::binary);if(!dm.read((char*)detail_mask.data(),detail_mask.size()))return 4;
 ifstream f("cost.bin",ios::binary);if(!f.read((char*)cost.data(),cost.size()*sizeof(uint16_t)))return 5;
 for(int y=0;y<H;y++){
  for(int c=0;c<K;c++)for(int x=0;x<W;x++)cp[(c*H+y)*(W+1)+x+1]=cp[(c*H+y)*(W+1)+x]+cost[(y*W+x)*K+c];
  for(int x=0;x<W;x++)err[y*W+x]=cost[(y*W+x)*K+K-1];row(y);
 }
 for(int w=10;w>=1;w--){for(int c=0;c<K-1;c++)for(int v=0;v<2;v++)generate(w,c,v);cerr<<"w"<<w<<" segments "<<cs.size()<<" spans "<<spans.size()<<endl;}
 size_t segments=cs.size();ifstream cf("curves.txt");if(!cf)return 7;
 int w,col,n;while(cf>>w>>col>>n){if(n<3||n>128)return 8;vector<Vertex> p(n);for(auto &v:p)if(!(cf>>v.first>>v.second))return 8;add_curve(p,w,col);}
 cerr<<"candidates "<<cs.size()<<" curves "<<cs.size()-segments<<" spans "<<spans.size()<<endl;
 ofstream out("selected-v5.txt");int used=0,count=0,poly=0;
 for(int phase=0;phase<2;phase++){
 const int cap=phase==0?1996:VERTEX_BUDGET;
 while(used+2<=cap){
  priority_queue<pair<int64_t,int>> q;
  for(int i=0;i<(int)cs.size();i++){int v=vertices(i);if(used+v>cap||(phase==0&&v==2))continue;int g=gain(i);if(g>0)q.emplace(priority(i,g),i);}
  int previous=used,stop=count+100;
  while(count<stop&&!q.empty()){
   auto [old,id]=q.top();q.pop();int nv=vertices(id);if(used+nv>cap)continue;
   int g=gain(id);if(g<=0)continue;
   auto s=priority(id,g);if(!q.empty()&&s<q.top().first){q.emplace(s,id);continue;}
   auto &v=cs[id];apply(id);out<<int(v.w)<<" "<<int(v.c)<<" "<<nv<<" "<<g;
   if(nv==2)out<<" "<<v.x1<<" "<<v.y1<<" "<<v.x2<<" "<<v.y2;
   else{for(auto [x,y]:curves.at(id))out<<" "<<x<<" "<<y;poly++;}
   out<<"\n";used+=nv;count++;
  }
  cerr<<"phase "<<phase<<" "<<count<<" strokes "<<used<<" vertices "<<poly<<" polylines error "<<accumulate(err.begin(),err.end(),0LL)<<endl;
  if(used==previous)break;
 }
  }
 if(!count)return 9;
 ofstream s("state.bin",ios::binary);s.write((char*)state.data(),state.size());
 return 0;
}
