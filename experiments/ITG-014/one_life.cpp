// ITG-014: independent single-life trials. C++17, optional OpenMP.
// Observer receives only its scaled completed waiting times. No burn-in or resets.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <random>
#include <vector>
#include <array>
#include <numeric>
using namespace std;
constexpr int reps=20, max_gaps=1000000;
constexpr int Ns[]={100,1000,10000,100000,1000000};
constexpr int lamps[]={2,3,4,5,3,4,5};
struct Out{
    int small[5],pair4[5],pair2[5],online[5];
    double early[32], clock;
    uint64_t seed;
};
// Everything available to the inference step is a list of local intervals.
// These summaries neither require global time nor use the number of other lamps.
Out observe(const vector<double>& x){
    Out out{};
    copy_n(x.data(),32,out.early);
    for (int j=0;j<5;j++){
        const int N=Ns[j];
        // The low-memory alternative can run as the readings arrive.
        // Same stored trace used here to compare the two estimates.
        double running=0;
        for(int k=0;k<N/2;k++)running+=x[k];
        const double cutoff=running/(2*N);
        for(int k=N/2;k<N;k++)out.online[j]+=(x[k]<=cutoff);
        const double h=accumulate(x.begin(),x.begin()+N,0.)/(4*N);
        for(int i=0;i<N;i++){
            if(x[i]<=h)out.small[j]++;
            if(i+3<N){
                double t=x[i]+x[i+1];
                if(t<=h)out.pair2[j]++;
                if(t+x[i+2]+x[i+3]<=h)out.pair4[j]++;
            }
        }
    }
    return out;
}

Out trial(int c,int rep){
    const int n=lamps[c];
    const bool B=c>=4,full=rep%2;
    const uint64_t seed=141220260000ULL+100*c+rep;
    mt19937_64 rng(seed);
    auto U=[&](){return ((rng()>>12)+.5)*0x1p-52;};
    const double clock=(rep%3==0?2.75:(rep%3==1?.37:1.));
    // Exponential event proposals: a lamp at rate 1 each; each pair at
    // rate check (the larger of formation and loss). Null proposals allowed.
    unsigned x=0,adj[5]={}; // all same initially
    int a[10],b[10],E=0;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        a[E]=i;b[E++]=j;
        if(full){adj[i]|=1u<<j;adj[j]|=1u<<i;}
    }
    const double check=B?1./(n-1):1.;
    const double birth=1./(4*(n-1)),rate=n+E*check;
    const double pass[]={1.,1./3,1./9,1./27,1./81};
    vector<double> gaps;gaps.reserve(max_gaps);
    double elapsed=0;
    bool first=true;
    while(gaps.size()<max_gaps){
        elapsed-=log(U())/rate;
        double event=U()*rate;
        if(event<n){
            int i=int(event);
            int same=__builtin_popcount(adj[i]&((x>>i&1u)?x:~x));
            if(U()<pass[same]){
                x^=1u<<i;
                if(!i){
                    if(first)first=false;else gaps.push_back(elapsed*clock);
                    elapsed=0;
                }
            }
        }else{
            int k=min(E-1,int((event-n)/check));
            int i=a[k],j=b[k];
            double accept=(adj[i]>>j&1u)?(((x>>i^x>>j)&1u)?1.:1./3):birth/check;
            if(U()<accept){
                adj[i]^=1u<<j;adj[j]^=1u<<i;
            }
        }
    }
    Out o=observe(gaps);o.clock=clock;o.seed=seed;
    return o;
}
int main(){
    array<Out,7*reps> all;
    #pragma omp parallel for schedule(dynamic,1)
    for(int k=0;k<7*reps;k++)all[k]=trial(k/reps,k%reps);
    printf("world,trial,seed,initial,clock");
    for(int n:Ns)printf(",single%d,two%d,four%d,online%d",n,n,n,n);
    for(int i=1;i<=32;i++)printf(",gap%d",i);
    puts("");
    for(int k=0;k<7*reps;k++){
        const auto& o=all[k];int c=k/reps;
        printf("%c%d,%d,%llu,%s,%.2f",c<4?'A':'B',lamps[c],k%reps+1,
               (unsigned long long)o.seed,k%2?"full":"empty",o.clock);
        for(int j=0;j<5;j++)printf(",%d,%d,%d,%d",o.small[j],o.pair2[j],o.pair4[j],o.online[j]);
        for(double g:o.early)printf(",%.12g",g);
        puts("");
    }
}
