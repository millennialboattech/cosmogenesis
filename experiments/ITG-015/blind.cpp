// ITG-015. C++17. Use -fopenmp for optional parallel runs.
// Each game: 2 independent stationary worlds and a private fair action bit.
// Raw letter = one action plus two endpoint pairs. No times or middle outcomes.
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
constexpr int runs=24, total=100000;
constexpr int sizes[]={2,3,4,5,8,3,4,5,8};
constexpr int checkpoints[]={100,1000,10000,100000};
constexpr U start_seed=2026122201500ULL;
const string alphabet="0123456789ABCDEFGHIJKLMNOPQRSTUV";
struct Random{
    mt19937_64 gen;
    explicit Random(U seed):gen(seed){}
    double u(){return ((gen()>>12)+.5)*0x1p-52;}
    int bit(){return int(gen()>>63);}
};
struct World{
    Random random;
    int n,D;
    unsigned color=0,neighbors[8]={};
    int E=0,a[28],b[28];
    double check,birth,rate,pass[8]={1.};
    void toggle(int i,int j){neighbors[i]^=1u<<j;neighbors[j]^=1u<<i;}
    World(int n0,bool B,U seed):random(seed),n(n0){
        check=B?1./(n-1):1.;
        birth=1./(4*(n-1));
        D=B?4:4*(n-1);
        for(int k=1;k<n;k++)pass[k]=pass[k-1]/3;
        // Stationary color mass per configuration is proportional to
        // ((D+1)/(D+3))^(h*(n-h)). Then draw the edges conditionally.
        double mass=0;
        vector<double> cumulative;
        for(unsigned x=0;x<(1u<<n);x++){
            int h=__builtin_popcount(x);
            mass+=pow((D+1.)/(D+3.),h*(n-h));
            cumulative.push_back(mass);
        }
        double threshold=random.u()*mass;
        color=unsigned(lower_bound(cumulative.begin(),cumulative.end(),threshold)-cumulative.begin());
        assert(color<(1u<<n));
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
            a[E]=i;b[E++]=j;
            if(random.u()<(same(i,j)?3./(D+3):1./(D+1)))toggle(i,j);
        }
        rate=n+E*check;
    }
    bool same(int i,int j)const{return !(((color>>i)^(color>>j))&1u);}
    // Uniformized attempts including rejected changes; time has been integrated out.
    int opportunity(bool enable){
        for(;;){
            double v=random.u()*rate;
            if(v<n){
                int i=int(v);
                int m=__builtin_popcount(neighbors[i]&((color>>i&1u)?color:~color));
                int y=random.u()<pass[m];
                if(y&&(i!=0||enable))color^=1u<<i;
                if(i==0)return y&&enable;
            }else{
                int k=min(E-1,int((v-n)/check)),i=a[k],j=b[k];
                double p=(neighbors[i]>>j&1u)?(same(i,j)?1./3:1.):birth/check;
                if(random.u()<p)toggle(i,j);
            }
        }
    }
    int block(int action){
        int x=opportunity(true);
        opportunity(action==1); // result suppressed
        int y=opportunity(true);
        return 2*x+y;
    }
};
struct Game{
    int side;
    array<array<unsigned,32>,4> hist{};
    string demo;
};
Game play(int c,int run,bool demo){
    int n=sizes[c];bool B=c>=5;
    U base=start_seed+10*(c*runs+run);
    Random controller(base),shadow(base+1),assign(base+2);
    World left(n,B,base+3),right(n,B,base+4);
    Game result;result.side=assign.bit();
    array<unsigned,32> hist{};
    int j=0;
    for(int i=1;i<=total;i++){
        int a=controller.bit(),u=shadow.bit();
        int l=left.block(result.side==0?a:u);
        int r=right.block(result.side==1?a:u);
        int code=a*16+4*l+r;
        ++hist[code];
        if(demo)result.demo.push_back(alphabet[code]);
        if(i==checkpoints[j])result.hist[j++]=hist;
    }
    assert(j==4);
    return result;
}
int main(){
    constexpr int cases=sizeof(sizes)/sizeof(int);
    vector<Game> results(cases*runs);
    #pragma omp parallel for schedule(dynamic,1)
    for(int k=0;k<cases*runs;k++)results[k]=play(k/runs,k%runs,k==0);
    ofstream out("counts.csv");
    out<<"world,trial,base_seed,side,N";
    for(char c:alphabet)out<<",c"<<c;
    out<<"\n";
    for(int k=0;k<cases*runs;k++){
        int c=k/runs;
        const Game& g=results[k];
        for(int j=0;j<4;j++){
            out<<(c>=5?'B':'A')<<sizes[c]<<","<<k%runs+1<<","<<start_seed+10*k<<","<<g.side<<","<<checkpoints[j];
            for(unsigned v:g.hist[j])out<<","<<v;
            out<<"\n";
        }
    }
    ofstream raw("diary.txt");
    for(int i=0;i<total;i+=100)raw<<results[0].demo.substr(i,100)<<"\n";
    return out&&raw?0:2;
}
