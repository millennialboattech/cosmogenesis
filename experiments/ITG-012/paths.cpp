// ITG-012. Independent event paths, optional OpenMP. C++17.
// Usage: paths A|B|V n trajectories seed block_deadline [post_hit_limit]
// Negative time means right censoring. No regular time grid.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
using u64=uint64_t;
using std::vector;

struct Row{double hit=-1,stay=-1,hazard=0; int edges=-1,weak=-1;};
Row simulate(int n,bool b,bool visit,u64 seed,double deadline,double post){
    std::mt19937_64 rng(seed);
    auto u=[&](){return ((rng()>>12)+.5)*0x1p-52;};
    auto pick=[&](int m){return int(u()*m);};
    const u64 mask=(u64(1)<<n)-1;
    u64 x=rng()&mask,a[64]={};
    vector<int> edges;
    edges.reserve(n*(n-1)/2);
    int ix[4096]={};
    double prob[64]={1};
    for(int i=1;i<=n;i++)prob[i]=prob[i-1]/3;
    auto deg=[&](int i){return __builtin_popcountll(a[i] & ((x>>i)&1?x:~x));};
    if(visit){
        // Rule B, stationary visits sampled at entrance. Lamp 0 is the last flip.
        x=0;
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(u()<(i==0?1./5:3./7)){
            int key=64*i+j;
            ix[key]=(int)edges.size();edges.push_back(key);
            a[i]|=u64(1)<<j;a[j]|=u64(1)<<i;
        }
    }
    Row r;
    double t=0;
    while(true){
        if(x==0||x==mask){
            if(r.hit<0){
                r.hit=t;r.edges=(int)edges.size();r.weak=n;
                for(int i=0;i<n;i++){
                    int d=deg(i);r.hazard+=prob[d];r.weak=std::min(r.weak,d);
                }
                if(post==0)return r;
            }
        } else if(r.hit>=0){r.stay=t-r.hit;return r;}
        // Flip attempts at total rate n, additions n/8. A checks an existing
        // edge at rate 1 per edge. B checks random pairs at total rate n/2.
        double rate=n*1.125+(b?n*.5:double(edges.size()));
        t-=std::log(u())/rate;
        if(t>(r.hit<0?deadline:r.hit+post))return r;
        double v=u()*rate;
        if(v<n){
            int i=pick(n);
            if(u()<prob[deg(i)])x^=u64(1)<<i;
            continue;
        }
        bool add=v<n*1.125;
        int i,j;
        if(add||b){
            i=pick(n);j=pick(n-1);if(j>=i)++j;
            if(i>j)std::swap(i,j);
        } else {
            assert(!edges.empty());int key=edges[pick((int)edges.size())];i=key/64;j=key%64;
        }
        int key=64*i+j;
        bool present=(a[i]>>j)&1;
        if(add==present)continue;
        if(add){ix[key]=(int)edges.size();edges.push_back(key);}
        else{
            if((((x>>i)^(x>>j))&1)==0&&u()>=1./3)continue;
            int k=ix[key];ix[edges.back()]=k;edges[k]=edges.back();edges.pop_back();
        }
        a[i]^=u64(1)<<j;a[j]^=u64(1)<<i;
    }
}
int main(int argc,char**argv){
    if(argc!=7)return 2;
    int n=atoi(argv[2]),m=atoi(argv[3]);
    auto seed=std::strtoull(argv[4],nullptr,10);
    double t=atof(argv[5]),post=atof(argv[6]);bool visit=*argv[1]=='V',b=visit||*argv[1]=='B';
    if(n<2||n>63||m<1||t<=0||post<0||(!b&&*argv[1]!='A'))return 2;
    vector<Row> res(m);
    #pragma omp parallel for schedule(dynamic,8)
    for(int i=0;i<m;i++)res[i]=simulate(n,b,visit,seed+i,t,post);
    puts("hit,stay,edges,min_degree,hazard");
    for(auto r:res)printf("%.12g,%.12g,%d,%d,%.12g\n",r.hit,r.stay,r.edges,r.weak,r.hazard);
}
