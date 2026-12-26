// 粉钻. Self-contained CPU renderer for the wide LED wall.
// Convex brilliant cuts, RGB dispersion, Fresnel and absorption inside every stone.
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <atomic>
#include <random>
using namespace std;
const double pi=acos(-1.),P=pi/180;
double sat(double x){return x<0?0:x>1?1:x;}
double sq(double x){return x*x;}
double soft(double x){x=sat(x);return x*x*(3-2*x);}
struct V{
  double x,y,z;
  double operator[](int i)const{return i==0?x:i==1?y:z;}
  V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
  V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
  V operator*(double t)const{return{x*t,y*t,z*t};}
  V& operator+=(V a){return *this=*this+a;}
};
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V unit(V a){return a*(1./sqrt(dot(a,a)));}
V rotZ(V a,double t){return{a.x*cos(t)-a.y*sin(t),a.x*sin(t)+a.y*cos(t),a.z};}
V rotX(V a,double t){return{a.x,a.y*cos(t)-a.z*sin(t),a.y*sin(t)+a.z*cos(t)};}
V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V mix(V a,V b,double t){return a+(b-a)*t;}
V white{1,.954,.935},pale{1,.412,.515},rose{1,.031,.154},mag{1,.006,.136},wine{.18,.002,.042};
mt19937 rng(42613);
double r(){return rng()*(1./4294967296.);}
double rr(double a,double b){return a+(b-a)*r();}
const int W=2048,H=452;
const double ppm=H/4.;
vector<V> hdr(W*H),fg(W*H),tmp(W*H);
struct Plane{V n;double h;};
struct Brilliant{
  vector<Plane> faces;
  V c;double size,tint,power;
  Brilliant(double x,double y,double radius,double pitch,double roll,double spin,double t,double energy):
    c{x,y,0},size(radius),tint(t),power(energy){
    double u=tan(34.6*P),v=tan(40.82*P);
    auto point=[&](int i,double rad,double z){
      double a=i*pi/8;
      return rotZ(rotX(rotZ({rad*cos(a),rad*sin(a),z},spin*P),-pitch*P),roll*P);
    };
    auto cut=[&](V a,V b,V c){
      V n=unit(cross(b-a,c-a));if(dot(n,a)<0)n=n*(-1);
      faces.push_back({n,dot(n,a)});
    };
    auto G=[&](int i){return point(i,1,.017);};
    auto D=[&](int i){return point(i,1,-.023);};
    auto T=[&](int i){return point(i,.558,.017+.442*u);};
    V tip=point(0,0,-.023-v);
    cut(T(0),T(2),T(4));
    for(int i=0;i<16;i+=2){
      V A=point(i+1,.777,.017+(1-.777*cos(pi/8))*u);
      V Q=point(i+1,.225,-.023-(1-.225*cos(pi/8))*v);
      cut(T(i),A,T(i+2));cut(T(i),A,G(i));
      cut(A,G(i),G(i+1));cut(A,G(i+1),G(i+2));
      cut(tip,Q,D(i));cut(Q,D(i),D(i+1));cut(Q,D(i+1),D(i+2));
      cut(G(i),D(i),G(i+1));cut(G(i+1),D(i+1),G(i+2));
    }
  }
};
vector<Brilliant> gems;
V studio(V p,V ray){
  V d=unit(p*.314+ray);
  double u=atan2(d.x,d.z),v=d.y+.045*sin(u*3);
  double a=sin(5*u+v*1.1),b=sin(16*u-v*3.3),k=cos(42*u+v*.61);
  V L=mix(V{.012,.0004,.005},wine,soft(.5+.57*a));
  L+=mag*(.9*max(.0,a)*sat(1.16+b));
  L+=pale*(.56*soft((v+.62)*2.9)*soft((-v+.28)*4.1)*soft((b-.08)*4.9));
  L+=white*(3.3*soft((abs(a)-.856)*12.)*soft((v+.81)*8.)*soft((.88-v)*7.));
  L+=pale*(1.04*soft((k-.72)*7.5)*soft((1-b)*2.5));
  L+=V{.56,.34,.63}*(.58*soft((.21-abs(v+.7))*9.));
  L=L*(.12+.88*soft((sin(u*3+v*2.)+.9)*5.));
  L=L*(.19+.81*soft((abs(v-.26)-.037)*85.));
  L+=white*(6.45*soft((.043-abs(v+.37))*83.)*soft((b+.26)*12.));
  L+=pale*(.41*soft((v-.733)*50.));
  L+=white*(12.5*soft((.011-abs(v-.568))*140.));
  L+=V{5,3.9,5.9}*soft((sin(21*u-2*v)-.984)*87.);
  return L;
}
constexpr double ior[3]={2.408,2.421,2.446};
constexpr double absorption[3]={.086,.81,.478};
double channel(const Brilliant &g,V q,V d,int i){
  double n=ior[i],atten=absorption[i]*g.tint,ans=0,weight=1.;
  for(int depth=0;depth<10;depth++){
    double len=1e6;const Plane* wall=nullptr;
    for(const auto&f:g.faces){
      double den=dot(f.n,d);
      if(den<=1e-10)continue;
      double h=f.h-dot(f.n,q);
      if(h>1e-9&&h<len*den){len=h/den;wall=&f;}
    }
    if(!wall)break;
    q+=d*len;
    weight*=exp(-atten*len);
    if(weight<.002)break;
    V N=wall->n;
    double c=dot(d,N),g2=1-sq(n)*(1-c*c);
    if(g2>0){
      double b=sqrt(g2);
      double F=.5*(sq((n*c-b)/(n*c+b))+sq((c-n*b)/(c+n*b)));
      V out=d*n+N*(b-c*n);
      ans+=weight*(1-F)*studio(q,out)[i];
      weight*=F;
      if(weight<.002)break;
    }
    d=d-N*(2*c);
  }
  return ans;
}
bool trace(const Brilliant&g,double x,double y,V &result){
  double radius=g.size;
  if(sq(x-g.c.x)+sq(y-g.c.y)>sq(radius*1.16))return false;
  V d=unit({x*.023,y*.023,-1}),eye={(x-g.c.x)/radius,(y-g.c.y)/radius,0};
  double t0=-8,t1=8; const Plane* wall=nullptr;
  for(const auto&f:g.faces){
    double start=f.h-dot(f.n,eye),s=dot(f.n,d);
    if(abs(s)<1e-10){if(start<0)return false;continue;}
    double t=start/s;
    if(s<0){if(t>t0){t0=t;wall=&f;}}
    else if(t<t1)t1=t;
    if(t0>t1)return false;
  }
  if(!wall)return false;
  V q=eye+d*t0,N=wall->n;
  double c=-dot(N,d),col[3];V sky=studio(q,d+N*(2*c));
  for(int i=0;i<3;i++){
    double n=ior[i],b=sqrt(1.-(1.-c*c)/(n*n)),F=.5*(sq((c-n*b)/(c+n*b))+sq((n*c-b)/(n*c+b)));
    V ray=d*(1./n)+N*(c/n-b);
    col[i]=sky[i]*F+channel(g,q,ray,i)*(1-F);
  }
  V color{col[0],col[1],col[2]};double dist=1;
  for(const auto&f:g.faces)if(&f!=wall)dist=min(dist,(f.h-dot(q,f.n))/sqrt(max(1e-9,1.-sq(dot(f.n,N)))));
  double rim=soft(1.-dist*radius*ppm/1.19);
  result=(color+mix(pale,white,abs(N.y))*(rim*(.156+.38*max(0.,N.x))))*g.power;
  return true;
}
V sky(double x,double y){
  V c{.0045,.00023,.0034};
  double h=exp(-sq(y*.525)),v=cos(x*1.43);
  c+=mag*(.158*h*(.72+.32*v));
  c+=wine*(1.19*exp(-sq(y-.44*sin(x*.84))));
  c+=V{.185,.009,.061}*exp(-sq(y*2.21)-sq(x*.11));
  for(int i=0;i<3;i++){
    double u=(x-.075*y)*(i==0?1.513:i==1?4.027:9.01)+sin(x*2.5)*.46;
    double z=abs(sin(u));
    c+=mix(rose,pale,.14+.11*i)*((.131+.09*v)*h*exp(-z*(4+i*3)));
    c+=pale*(.144*h*exp(-z*65.)*(.56+.44*cos(5*y+u*.7)));
  }
  c+=pale*(.522*exp(-sq((y-.104+.19*sin(x*.34))*12.)-sq(x*.183)));
  return c;
}
void blur(int R){
  double k=1./(2*R+1);
  for(int y=0;y<H;y++){
    V a{};int idx=y*W;
    for(int x=-R;x<=R;x++)a+=fg[idx+max(x,0)];
    for(int x=0;x<W;x++){
      tmp[idx+x]=a*k;
      a+=fg[idx+min(x+R+1,W-1)]-fg[idx+max(x-R,0)];
    }
  }
  for(int x=0;x<W;x++){
    V a{};for(int y=-R;y<=R;y++)a+=tmp[x+max(y,0)*W];
    for(int y=0;y<H;y++){
      fg[x+y*W]=a*k;
      a+=tmp[x+min(y+R+1,H-1)*W]-tmp[x+max(y-R,0)*W];
    }
  }
}
void star(int x0,int y0,int R,double ang,double energy,V tint){
  for(int y=max(0,y0-R);y<=min(H-1,y0+R);y++)for(int x=max(0,x0-R);x<=min(W-1,x0+R);x++){
    double dx=x-x0,dy=y-y0,dist=hypot(dx,dy)/R;if(dist>1)continue;
    double u=dx*cos(ang)+dy*sin(ang),v=dy*cos(ang)-dx*sin(ang);
    double axis=min(abs(u),abs(v));
    double e=.184*exp(-7*dist)+1.12*exp(-60*dist);
    e+=1.36*exp(-axis*(1.2+4*dist))*sq(1-dist);
    e+=.538*exp(-abs(abs(u)-abs(v))*1.3-7*dist);
    e+=.071*exp(-abs(dy)*.34-3*dist);
    hdr[x+y*W]+=tint*(e*energy);
  }
}
void bokeh(){
  for(int i=0;i<1820;i++){
    int x0=r()*W,y0=r()*H;
    double size=i<105?rr(2.3,17.):rr(.22,1.57);
    int R=ceil(size*1.97);V c=mix(rose,white,r())*((size>2?.115:1.14)*r());
    for(int y=max(0,y0-R);y<=min(H-1,y0+R);y++)for(int x=max(0,x0-R);x<=min(W-1,x0+R);x++){
      double d=hypot(x-x0,y-y0)/size;
      double level=size>2?soft((1.24-d)*2.25)*(.712+.41*exp(-sq((d-.77)*7.))):exp(-d*d*.91);
      hdr[x+y*W]+=c*level;
    }
  }
}
void glitter(){
  vector<pair<double,int>> peaks;
  for(int y=3;y<H-3;y++)for(int x=3;x<W-3;x++){
    int i=y*W+x;
    if(hdr[i].y>.87)peaks.push_back({hdr[i].y*(.5+r()*.5),i});
  }
  sort(peaks.rbegin(),peaks.rend());vector<pair<int,int>> centers;
  for(auto &p:peaks){
    int x=p.second%W,y=p.second/W;bool ok=true;
    for(auto &q:centers)if(sq(x-q.first)+sq(y-q.second)<sq(82.)){ok=false;break;}
    if(!ok)continue;
    int n=centers.size();centers.push_back({x,y});
    star(x,y,n<7?rr(60,98):rr(15,49),rr(-.21,.21),n<7?3.31:1.91,white);
    if(n>42)break;
  }
}
unsigned char encode(double p){
  p*=.85;
  double a=(p*(2.51*p+.03))/(p*(2.43*p+.59)+.14);
  return max(0,min(255,int(255*pow(sat(a),1./2.22)+r())));
}
int main(int ac,char**av){
  int aa=ac>1?max(1,atoi(av[1])):2;
  gems.emplace_back(0,.337,2.468,61,-7.48,17,1.34,.99);
  gems.emplace_back(-4.75,-.036,1.423,39,31,2,1.78,.812);
  gems.emplace_back(4.85,.117,1.477,41,-41,32,1.45,.879);
  gems.emplace_back(-8.73,-.26,1.762,70,-33,23,1.94,.65);
  gems.emplace_back(8.895,-.27,1.79,25,36,41,1.68,.676);
  for(int sign:{-1,1})for(int i=0;i<27;i++){
    double x,y,z;int n=0;
    do{
      x=sign*rr(1.1,9.35);y=rr(-2.11,2.116);
      z=i<3?rr(.242,.431):rr(.052,.205);n++;
    }while(n<94&&any_of(gems.begin(),gems.end(),[=](const Brilliant&b){return hypot(b.c.x-x,b.c.y-y)<(b.size+z)*1.01;}));
    if(n<94)gems.emplace_back(x,y,z,rr(12,155),r()*360,r()*360,rr(1.,2.51),rr(.25,.75));
  }
  atomic_int nextrow{0};
  vector<thread> crew;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++)hdr[x+y*W]=sky((x-W*.5)/ppm,(H*.5-y)/ppm);
  bokeh();
  for(int i=0;i<8;i++)crew.emplace_back([&](){
    for(;;){
      int y=nextrow.fetch_add(1);if(y>=H)break;
      for(int x=0;x<W;x++){
        V sum{};int index=x+y*W;
        for(int j=0;j<aa;j++)for(int k=0;k<aa;k++){
          double u=(x+(k+.5)/aa-W*.5)/ppm,v=(H*.5-y-(j+.5)/aa)/ppm;
          V c=hdr[index];
          for(auto&g:gems)if(trace(g,u,v,c))break;
          sum+=c;
        }
        hdr[index]=sum*(1./(aa*aa));
      }
    }
  });
  for(auto &t:crew)t.join();
  glitter();
  for(int i=0;i<W*H;i++)fg[i]=hdr[i]*soft((hdr[i].x-.47)*1.13);
  for(int radius:{3,13,43}){
    blur(radius);blur(radius);
    for(int i=0;i<W*H;i++)hdr[i]+=fg[i]*(radius==3?.109:radius==13?.107:.099);
  }
  printf("P6\n%d %d\n255\n",W,H);
  for(const auto&c:hdr){putchar(encode(c.x));putchar(encode(c.y));putchar(encode(c.z));}
}
