#include <math.h>
#include <stdint.h>
#include <stdlib.h>
typedef struct{double x,y,z,u,v;} V;
void draw(unsigned char *out,unsigned char *pic,int w,int h,V *p,int nx,int ny){
 float *depth=calloc(1080*1920,sizeof(float));
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)for(int k=0;k<2;k++){
 V *q=p+j*(nx+1)+i,a=q[k*(nx+2)],b=q[1],c=q[nx+1];
 double X=b.x-a.x,Y=b.y-a.y,Z=b.z-a.z,U=c.x-a.x,T=c.y-a.y,R=c.z-a.z,D=X*T-Y*U;
 if(fabs(D)<.00001)continue;
 double lx=Y*R-Z*T,ly=Z*U-X*R;
 double shade=.36+.64*fabs((D-.36*lx-.45*ly)/sqrt(D*D+lx*lx+ly*ly));
 int x1=fmax(0,floor(fmin(a.x,fmin(b.x,c.x)))),x2=fmin(1079,ceil(fmax(a.x,fmax(b.x,c.x))));
 int y1=fmax(0,floor(fmin(a.y,fmin(b.y,c.y)))),y2=fmin(1919,ceil(fmax(a.y,fmax(b.y,c.y))));
 for(int y=y1;y<=y2;y++)for(int x=x1;x<=x2;x++){
 double l=((x-a.x)*T-(y-a.y)*U)/D,m=((y-a.y)*X-(x-a.x)*Y)/D,n=1-l-m;
 if(l<-.00001||m<-.00001||n<-.00001)continue;
 double z=2000+a.z*n+b.z*l+c.z*m;
 int t=y*1080+x;if(z<depth[t])continue;depth[t]=z;
 int u=fmin(w-1,fmax(0,round((a.u*n+b.u*l+c.u*m)*(w-1)))),v=fmin(h-1,fmax(0,round((a.v*n+b.v*l+c.v*m)*(h-1))));
 for(int r=0;r<3;r++)out[3*t+r]=fmin(255,pic[3*(v*w+u)+r]*shade);
 }}
 free(depth);
}
