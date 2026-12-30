// Direct, labelled travellers. No transition matrices. C++17 standard library.
#include <array>
#include <iostream>
#include <numeric>
#include <random>
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
constexpr int N=9, B=32768;
using Nine=array<int,N>;
constexpr array<int,7> rates={0,1,10,50,100,250,500};  // permille
constexpr array<int,7> times={1,2,4,8,16,64,128};
constexpr uint32_t seed=2026122521u;
mt19937 gen(seed);
int roll(int n){
    const uint64_t size=uint64_t(1)<<32, limit=size-size%n;
    uint32_t u;
    do {u=gen();} while (u>=limit);
    return int(u%n);
}
struct State { Nine bit, origin; };
struct Line {
    long long sources=0,accuracy=0,fidelity=0,unanimity=0,matched=0,intact=0,split104=0,spread=0;
    void record(const State& v,const Nine& vote){
        Nine present{};
        int yes=0,a=0,b=0,k=0;
        for(int i=0;i<N;i++){
            const int j=v.origin[i];
            present[j]=1;
            yes+=vote[j]; k+=v.bit[i];
            a+=(j==0||j==2||j==3||j==4);
            b+=(j==0||j==4);
        }
        const int n=accumulate(present.begin(),present.end(),0);
        sources+=n;
        accuracy+=(yes>=5);
        fidelity+=((yes>=5)==(accumulate(vote.begin(),vote.end(),0)>=5));
        unanimity+=(yes==0||yes==9);
        matched+=(k==0||k==9);
        intact+=(n==9);
        split104+=(a>=5 && b<5);
        spread+=k*(9-k);
    }
};
Line results[7][7];
int main(){
    for(int run=0;run<B;run++){
        State first{};
        Nine vote{};
        for(int i=0;i<N;i++){first.origin[i]=i;first.bit[i]=roll(2);vote[i]=(roll(5)!=0);}
        array<State,7> worlds;
        worlds.fill(first);
        int obs=0;
        for(int t=1;t<=128;t++){
            Nine chair{},noise{},turn{};
            iota(chair.begin(),chair.end(),0);
            for(int i=8;i>0;i--)swap(chair[i],chair[roll(i+1)]);
            const int common=roll(2);
            for(int i=0;i<N;i++){noise[i]=roll(1000);turn[i]=roll(2);}
            for(int world=0;world<7;world++){
                const State &old=worlds[world];
                State now{};
                Nine dir{}, requests{};
                for(int j=0;j<N;j++){
                    int who=chair[j];
                    dir[j]=old.bit[who]^common^(t>1 && noise[who]<rates[world]);
                    requests[(j+(dir[j]?1:8))%9]++;
                }
                for(int j=0;j<N;j++){
                    int who=chair[j];
                    int f=(j+(dir[j]?1:8))%9;
                    // Only those with a duplicate request redraw, each separately.
                    now.bit[who]=requests[f]==2 ? turn[who] : dir[j];
                    int source=chair[(j+(now.bit[who]?1:8))%9];
                    now.origin[who]=old.origin[source];
                }
                worlds[world]=now;
                if(t==times[obs])results[world][obs].record(now,vote);
            }
            if(t==times[obs])obs++;
        }
    }
    cout<<"seed,trials,permille,g,sources,accuracy,fidelity,unanimity,matched,intact,split104,spread\n";
    for(int w=0;w<7;w++)for(int j=0;j<7;j++){
        auto r=results[w][j];
        cout<<seed<<','<<B<<','<<rates[w]<<','<<times[j]<<','<<r.sources<<','<<r.accuracy
            <<','<<r.fidelity<<','<<r.unanimity<<','<<r.matched<<','<<r.intact<<','<<r.split104<<','<<r.spread<<'\n';
    }
}
