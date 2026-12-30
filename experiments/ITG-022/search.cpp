// ITG-022. C++17, no external library. Count supports and shortest schedules.
#include <algorithm>
#include <array>
#include <functional>
#include <iostream>
#include <map>
#include <queue>
#include <utility>
#include <vector>
using namespace std;
using Table = array<int,512>;
using Relation = array<int,10>;  // bit j is set iff weight j is reachable
using Plan = vector<vector<int>>;
Table next_state[256], weight;

void prepare() {
    for(int s=0;s<512;++s) {
        for(int i=0;i<9;++i) {
            auto b=[&](int k){return (s>>(k%9))&1;};
            int code=4*b(i+8)+2*b(i)+b(i+1);
            weight[s]+=b(i);
            for(int r=0;r<256;++r)
                next_state[r][s]|=((r>>code)&1)<<i;
        }
    }
}
struct Catalog {
    map<Relation,vector<int>> shortest;
    int words=0;
    vector<int> alphabet;
    // No quotient by rotation; visit every input on every branch.
    void generate(const Table &image,vector<int> w,int depth) {
        if(!depth) return;
        for(int r:alphabet) {
            Table y;
            Relation d{};
            for(int x=0;x<512;++x) {
                y[x]=next_state[r][image[x]];
                d[weight[x]] |= 1<<weight[y[x]];
            }
            ++words;
            w.push_back(r);
            auto it=shortest.find(d);
            if(it==shortest.end()||it->second.size()>w.size()) shortest[d]=w;
            generate(y,w,depth-1);
            w.pop_back();
        }
    }
};
void print_vec(const vector<int>& v){
    cout<<"[";
    for(size_t i=0;i<v.size();++i) cout<<(i?",":"")<<v[i];
    cout<<"]";
}
void solve(int depth,bool stable) {
    Catalog c;
    for(int r=0;r<256;++r)
        if(!stable || (r>=128 && !(r&1))) c.alphabet.push_back(r);
    Table identity;
    for(int x=0;x<512;++x) identity[x]=x;
    c.generate(identity,{},depth);
    vector<pair<Relation,vector<int>>> edges(c.shortest.begin(),c.shortest.end());
    using Item = pair<int,int>;
    priority_queue<Item,vector<Item>,greater<Item>> todo;
    // Both coordinates use ten bits. Empty sets cannot occur.
    const int start=31+(992<<10), goal=1+(512<<10);
    map<int,int> dist;
    map<int,Plan> path;
    todo.emplace(0,start); dist[start]=0;
    int settled=0;
    while(!todo.empty()) {
        auto [cost,s]=todo.top(); todo.pop();
        if(dist.at(s)!=cost) continue;
        ++settled;
        if(s==goal) break;
        for(const auto &edge:edges) {
            int a=0,b=0;
            for(int i=0;i<10;++i) {
                if(s & (1<<i)) a|=edge.first[i];
                if(s & (1<<(i+10))) b|=edge.first[i];
            }
            if(a&b) continue; // identical input to the rest of the schedule is possible
            int t=a+(b<<10), alt=cost+int(edge.second.size());
            auto found=dist.find(t);
            if(found!=dist.end() && found->second<=alt) continue;
            dist[t]=alt;
            path[t]=path[s]; path[t].push_back(edge.second);
            todo.emplace(alt,t);
        }
    }
    cout<<"{\"max_block\":"<<depth<<", \"rules\":"<<c.alphabet.size()
        <<", \"words\":"<<c.words<<", \"relations\":"<<edges.size()
        <<", \"settled\":"<<settled<<", \"minimum\":";
    if(dist.count(goal)) {
        cout<<dist.at(goal)<<", \"witness\":[";
        bool comma=false;
        for(const auto &w:path[goal]) {
            if(comma) cout<<",";
            print_vec(w); comma=true;
        }
    } else {
        cout<<"null, \"closed_pairs\":[";
        bool comma=false;
        for(const auto &[s,d]:dist) {
            if(comma) cout<<",";
            print_vec({s&1023,s>>10}); comma=true;
        }
    }
    cout<<"]}";
}
int main() {
    prepare();
    cout<<"[\n";
    solve(1,false); cout<<",\n";
    solve(2,false); cout<<",\n";
    solve(3,true); cout<<"\n]\n";
}
