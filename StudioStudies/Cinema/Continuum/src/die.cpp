#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
using V=double __attribute__((ext_vector_type(3)));
static inline V abs3(V p){return V{fabs(p.x),fabs(p.y),fabs(p.z)};}
static inline double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V norm(V p){return p/sqrt(max(1.e-11,dot(p,p)));}
static inline double smooth(double x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
struct Rot{
 V a,b,c;
 V local(V p)const{return V{dot(p,a),dot(p,b),dot(p,c)};}
 V world(V p)const{return a*p.x+b*p.y+c*p.z;}
};
static inline V tex(uint8_t *buf,int w,int h,double u,double v){
 double x=clamp(.5+.5*u,0.,.999999)*(w-1), y=clamp(.5+.5*v,0.,.999999)*(h-1);
 int i=int(x),j=int(y);double fx=x-i,fy=y-j;V out={0,0,0};
 for(int ch=0;ch<3;ch++){
  auto p=buf+3*(j*w+i)+ch;
  out[ch]=((1-fx)*p[0]+fx*p[3])*(1-fy)+((1-fx)*p[3*w]+fx*p[3*w+3])*fy;
 }
 return out;
}
static inline double pip(double x,double y,int k){
 double a=fabs(x),b=fabs(y);
 double d=(k==1||k==3||k==5)?x*x+y*y:5;
 if(k==6)d=min(d,(a-.51)*(a-.51)+b*b);
 if(k>=4||((k==2||k==3)&&x*y>0))d=min(d,(a-.51)*(a-.51)+(b-.51)*(b-.51));
 return sqrt(d);
}
extern "C" void render(uint8_t *out,uint8_t *post,uint8_t *portrait,double *r,double cx,double cy,double width,double height,double tick){
 Rot rot={{r[0],r[3],r[6]},{r[1],r[4],r[7]},{r[2],r[5],r[8]}};
 double f=1880.,s=width*.5;
 V dim={1,height/width,1};
 double radius=.015+.105*smooth(tick/6),sz=1+f/s;
 V origin=rot.local(V{0,0,sz});
 V key=norm(V{-.55,-.82,.7});
 int R=ceil(1.42*height);
 for(int y=max(0,int(cy-R));y<min(1920,int(cy+R));y++)for(int x=max(0,int(cx-R));x<min(1080,int(cx+R));x++){
  V rd=norm(V{x+.5-cx,y+.5-cy,-f}),ray=rot.local(rd);
  double enter=0,exit=1e5;
  for(int j=0;j<3;j++){
   double a=(-dim[j]-origin[j])/ray[j],b=(dim[j]-origin[j])/ray[j];
   enter=max(enter,min(a,b));exit=min(exit,max(a,b));
  }
  if(enter>=exit)continue;
  V p,n;
  bool hit=false;
  for(int k=0;k<14;k++){
   p=origin+ray*enter;
   V d=abs3(p)-dim+radius;
   n=V{copysign(max(0.,d.x),p.x),copysign(max(0.,d.y),p.y),copysign(max(0.,d.z),p.z)};
   double dist=sqrt(dot(n,n))-radius;
   if(dist<.00075){hit=true;break;}
   enter+=dist;if(enter>exit)break;
  }
  if(!hit)continue;
  n=norm(n);
  V q=p/dim,A=abs3(n);
  int axis=A.x>A.y?(A.x>A.z?0:2):(A.y>A.z?1:2);
  int sign=n[axis]>0?1:-1;
  int num=sign>0?(axis==2?1:axis+2):(axis==2?6:5-axis);
  double u=q[(axis+1)%3]*sign,v=q[(axis+2)%3];
  double dist=pip(u,v,num);
  V N=norm(rot.world(n)),refl=rd-2*dot(rd,N)*N;
  double edge=pow(1.-clamp(-dot(N,rd),0.,1.),3.);
  double l=clamp(.55+.55*dot(N,key)+.26*edge,.26,1.22);
  double grain=(sin((x*121.12+y*344.4))*1.8);
  double rim=pow(max(0.,dot(q,q)-1.)*.5,2.);
  V col=V{160+46*rim,6+12*rim,20+12*rim}*l+V{54,2,0}*(.45+.45*sin(p.x*2+p.y*2.7-p.z));
  if(dist<.173){
   double dark=smooth((dist-.134)/.031);
   col=(V{252,228,191}*(.66+.37*l)-dark*V{152,150,148})*(.95+.08*cos(v*6));
  }
  double coverage=0;
  if(num==1){
   double k=smooth((tick-6)/7);
   double b=(1-k)*1.54+k*.755;
   double du=smooth((b-hypot(u,v))/.012);
   V video=tex(post,720,1280,u,v);
   if(k>0)video=video*(1-k)+tex(portrait,480,480,(.66913*u-.74314*v)/b,(.74314*u+.66913*v)/b)*k;
   col=col*(1-du)+video*du;
   coverage=du;
  }
  // Three strip lights. Reflections occupy the rounded edges and lacquer.
  double strip=exp(-pow((refl.x+.27+.18*refl.y)/.12,2))*smooth((refl.z+.1)*3);
  double cool=exp(-pow((refl.y+.78)/.064,2));
  double glint=pow(max(0.,dot(refl,key)),85.);
  V spec=V{97,106,131}*strip+V{119,113,95}*cool+V{168,166,143}*glint+V{71,86,97}*edge;
  col+=spec*(1-coverage*.82)+grain;
  auto dst=out+4*(y*1080+x);
  for(int j=0;j<3;j++)dst[j]=clamp(col[j],0.,255.);
  dst[3]=255;
 }
}
