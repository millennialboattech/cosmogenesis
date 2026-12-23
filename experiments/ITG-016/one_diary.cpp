// ITG-016 / blind assignment. g++ -O3 -std=c++17 [-fopenmp] one_diary.cpp -o one_diary
// A single world per trial, no reset. Only the opportunity order is observed.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <random>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int trials=48;
constexpr int prefixes[]={100,1000,10000,100000};
constexpr int sizes[]={2,3,4,5,3,4,5,3};
constexpr const char* names[]={"A2","A3","A4","A5","B3","B4","B5","A3weak"};
constexpr int groups=sizeof(sizes)/sizeof(int);
constexpr U root=20261222160000ULL;
struct RNG{
    mt19937_64 engine;
    explicit RNG(U seed):engine(seed){}
    double unit(){return ((engine()>>12)+.5)*0x1p-52;}
    int bits(int k){return int(engine()>>(64-k));}
};
struct World{
    int n,ne=0;
    unsigned color=0,edge[5]={};
    int first[10],second[10];
    double gamma,beta,rate,r[5]={1};
    RNG rng;
    bool same(int i,int j){return ((color>>i^color>>j)&1)==0;}
    void toggle(int i,int j){edge[i]^=1u<<j;edge[j]^=1u<<i;}
    World(int size,bool B,U seed):n(size),rng(seed){
        gamma=B?1./(n-1):1.;
        beta=.25/(n-1);
        int D=B?4:4*(n-1);
        vector<double> cdf;
        double sum=0;
        for(unsigned x=0;x<(1u<<n);x++){
            int h=__builtin_popcount(x);
            sum+=pow((D+1.)/(D+3.),h*(n-h));
            cdf.push_back(sum);
        }
        color=min(unsigned(cdf.size()-1),unsigned(lower_bound(cdf.begin(),cdf.end(),rng.unit()*sum)-cdf.begin()));
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
            first[ne]=i;second[ne++]=j;
            if(rng.unit()<(same(i,j)?3./(D+3):1./(D+1)))toggle(i,j);
        }
        for(int i=1;i<n;i++)r[i]=r[i-1]/3;
        rate=n+ne*gamma;
    }
    int act(int j){
        unsigned friends=edge[j]&((color>>j&1u)?color:~color);
        int count=__builtin_popcount(friends);
        if(rng.unit()>=r[count])return 0;
        color^=1u<<j;
        return 1;
    }
    // Background until the next lamp-0 opportunity. Its attempt is decided by caller.
    void wait_local(){
        for(;;){
            double x=rng.unit()*rate;
            if(x<1)return;
            if(x<n){act(int(x));continue;}
            int k=min(ne-1,int((x-n)/gamma)),i=first[k],j=second[k];
            double prob=(edge[i]>>j&1u)?(same(i,j)?1./3:1.):beta/gamma;
            if(rng.unit()<prob)toggle(i,j);
        }
    }
};
struct History{
    array<array<int,16>,4> counts{};
    string sample;
};
History play(int group,U seed,int direct,bool save){
    RNG cmd(seed+1),order(seed+2),pass(seed+3);
    World w(sizes[group],group>=4&&group<=6,seed+4);
    History out;
    array<int,16> hist{};
    for(int b=1,p=0;b<=prefixes[3];b++){
        w.wait_local();
        int x=w.act(0);
        int mask=cmd.bits(2); // 0 = skip, 1 = left, 2 = right, 3 = both
        w.wait_local();
        int first=order.bits(1);
        for(int s:{first,1-first})if((mask>>s)&1){
            int j=(s==direct?0:1);
            if(group==7 && j==0 && pass.bits(2)!=0)continue; // stress test, unknown loss
            w.act(j);
        }
        w.wait_local();
        int y=w.act(0);
        int code=4*mask+2*x+y;
        hist[code]++;
        if(save)out.sample+="0123456789ABCDEF"[code];
        if(b==prefixes[p])out.counts[p++]=hist;
    }
    return out;
}
int main(){
    vector<History> histories(groups*trials);
    vector<int> keys(groups*trials);
    #pragma omp parallel for schedule(dynamic,1)
    for(int t=0;t<groups*trials;t++){
        U seed=root+10*t;
        RNG coin(seed);
        keys[t]=coin.bits(1);
        int g=t/trials;
        histories[t]=play(g,seed,keys[t],g==0||t==trials);
        if(g==0){
            auto mirror=play(g,seed,1-keys[t],true);
            assert(histories[t].sample==mirror.sample);
            assert(histories[t].counts==mirror.counts);
        }
    }
    ofstream c("counts.csv"),k("key.csv"),d("diary.txt");
    // Key is intentionally separate. No seed, world or label in the input to decide().
    c<<"id,N";
    for(char a:string("0123456789ABCDEF"))c<<",c"<<a;
    c<<"\n";k<<"id,world,trial,direct,seed\n";
    for(int t=0;t<groups*trials;t++){
        k<<t+1<<","<<names[t/trials]<<","<<t%trials+1<<","<<keys[t]<<","<<root+10*t<<"\n";
        for(int j=0;j<4;j++){
            c<<t+1<<","<<prefixes[j];
            for(int v:histories[t].counts[j])c<<","<<v;
            c<<"\n";
        }
    }
    for(int i=0;i<prefixes[3];i+=100)d<<histories[trials].sample.substr(i,100)<<"\n";
    return c&&k&&d?0:1;
}
