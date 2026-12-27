/* Riempimento poligoni (tinta unita e con texture), mare e sprite.
   Codice ARM eseguito dalla IWRAM: e' la parte critica per la velocita'. */
#include "race.h"
#include "raster.h"
u16 *fb;                        /* pagina nascosta, Mode 4: 240x160, scritture a 16 bit */
extern const u16 RDY[512];      /* 65536/n */
typedef struct { s32 x,u,v; } Edge;
static Edge el[160], er[160];

/* la VRAM accetta solo scritture a 16 bit: volatile impedisce al compilatore di ridurle a un byte */
static inline void put1(u16*p,int odd,u32 c){ volatile u16*q=p; *q= odd ? ((*q&0x00ff)|(c<<8)) : ((*q&0xff00)|c); }

void fill_span(int y,int a,int b,u32 c){        /* pixel [a,b) */
  if(a<0)a=0; if(b>240)b=240; if(a>=b)return;
  u16*p=fb+y*120+(a>>1);
  if(a&1){ put1(p++,1,c); a++; }
  int n=(b-a)>>1; u32 cc=c|(c<<8);
  while(n>=4){ p[0]=cc;p[1]=cc;p[2]=cc;p[3]=cc; p+=4; n-=4; }
  while(n-->0)*p++=cc;
  if((b&1)&&b>a) put1(p,0,c);
}
void tex_pairs(u16*,int,u32,u32,u32,u32,const u8*);
static void tex_span(int y,int a,int b,s32 u,s32 v,s32 du,s32 dv,const u8*t){
  if(a<0){ u-=du*a; v-=dv*a; a=0; } if(b>240)b=240; if(a>=b)return;
  u16*p=fb+y*120+(a>>1);
  u32 U_=(u32)u<<10, D_=(u32)du<<10;   /* la parte intera di u sta nei 6 bit alti */
  #define TX (t[((v>>10)&0xfc0)|(U_>>26)])
  if(a&1){ put1(p++,1,TX); U_+=D_; v+=dv; a++; }
  int n=(b-a)>>1;
  if(n>0){
    tex_pairs(p,n,U_,D_,v,dv,t);
    p+=n; U_+=D_*(2*n); v+=dv*(2*n);
  }
  if((b-a)&1) put1(p,0,TX);
  #undef TX
}
static s16 fl[160], fr[160];
static void flat_poly(const s32*v,int n,int top,int bot,u32 color){
  for(int y=top;y<bot;y++){ fl[y]=240; fr[y]=0; }
  for(int i=0;i<n;i++){
    const s32*p=&v[i*4], *q=&v[((i+1==n)?0:i+1)*4];
    if(p[1]>q[1]){ const s32*t=p;p=q;q=t; }
    int a=(p[1]+255)>>8, b=(q[1]+255)>>8;
    if(a<top)a=top; if(b>bot)b=bot; if(a>=b)continue;
    s32 dy=q[1]-p[1]; int sh=0; while((dy>>sh)>=512) sh++;
    s32 sx=(s32)(((long long)(q[0]-p[0])*RDY[dy>>sh])>>sh);
    s32 x=(p[0]<<8)+(s32)(((long long)sx*((a<<8)-p[1]))>>8);
    for(int y=a;y<b;y++,x+=sx){
      s32 c=(x+0xffff)>>16; if(c<0)c=0; if(c>240)c=240;
      if(c<fl[y])fl[y]=c; if(c>fr[y])fr[y]=c;
    }
  }
  u32 cc=color|(color<<8); cc|=cc<<16;
  for(int y=top;y<bot;y++){
    int a=fl[y], b=fr[y]; if(a>=b)continue;
    u16*p=fb+y*120+(a>>1);
    if(a&1){ put1(p++,1,color); a++; }
    int m=(b-a)>>1;
    if(m>0){
      if((u32)p&2){ *p++=cc; m--; }
      u32*w=(u32*)p;
      for(;m>=8;m-=8){ *w++=cc; *w++=cc; *w++=cc; *w++=cc; }
      for(;m>=2;m-=2) *w++=cc;
      p=(u16*)w; if(m) *p++=cc;
    }
    if(b&1 && b>a) put1(p,0,color);
  }
}
/* v = per ogni vertice: x, y (8.8 in pixel), u, v (16.16 in texel).  tex=0 -> tinta unita */
void draw_poly(const s32 *v,int n,const u8*tex,u32 color){
  s32 ymin=1<<30,ymax=-(1<<30),xmin=1<<30,xmax=-(1<<30);
  for(int i=0;i<n;i++){ s32 x=v[i*4],y=v[i*4+1];
    if(y<ymin)ymin=y; if(y>ymax)ymax=y; if(x<xmin)xmin=x; if(x>xmax)xmax=x; }
  if(xmax<0||xmin>(240<<8))return;
  int top=(ymin+255)>>8, bot=(ymax+255)>>8;
  if(top<0)top=0; if(bot>160)bot=160; if(top>=bot)return;
  if(!tex){ flat_poly(v,n,top,bot,color); return; }
  for(int y=top;y<bot;y++){ el[y].x=0x7fffffff; er[y].x=-0x7fffffff; }
  for(int i=0;i<n;i++){
    const s32*p=&v[i*4], *q=&v[((i+1==n)?0:i+1)*4];
    if(p[1]>q[1]){ const s32*t=p;p=q;q=t; }
    int a=(p[1]+255)>>8, b=(q[1]+255)>>8;
    if(a<top)a=top; if(b>bot)b=bot; if(a>=b)continue;
    s32 dy=q[1]-p[1]; int sh=0; while((dy>>sh)>=512) sh++;
    u32 r=RDY[dy>>sh];
    #define SLOPE(d) ((s32)(((long long)(d)*r)>>(sh)))
    s32 pre=(a<<8)-p[1];
    s32 sx=SLOPE(q[0]-p[0]);                 /* x 16.16 per riga */
    s32 x=(p[0]<<8)+(s32)(((long long)sx*pre)>>8);
    s32 su=0,sv=0,u=0,w=0;
    if(tex){
      su=(s32)(((long long)((q[2]-p[2])>>8)*r)>>sh); sv=(s32)(((long long)((q[3]-p[3])>>8)*r)>>sh);
      u=p[2]+(s32)(((long long)su*pre)>>8); w=p[3]+(s32)(((long long)sv*pre)>>8);
    }
    for(int y=a;y<b;y++,x+=sx,u+=su,w+=sv){
      if(x<el[y].x){el[y].x=x;el[y].u=u;el[y].v=w;}
      if(x>er[y].x){er[y].x=x;er[y].u=u;er[y].v=w;}
    }
  }
  for(int y=top;y<bot;y++){
    s32 a=(el[y].x+0xffff)>>16, b=(er[y].x+0xffff)>>16;
    if(a>=b)continue;
    if(!tex){ fill_span(y,a,b,color); continue; }
    s32 w=er[y].x-el[y].x; int sh=0; while((w>>(16+sh))>=511) sh++;
    u32 r=RDY[((w>>(8+sh))+128)>>8];
    /* 32 bit bastano: la differenza di u,v dentro un riquadro e' piccola */
    s32 du=(((er[y].u-el[y].u)>>8)*(s32)r)>>(8+sh);
    s32 dv=(((er[y].v-el[y].v)>>8)*(s32)r)>>(8+sh);
    tex_span(y,a,b,el[y].u,el[y].v,du,dv,tex);
  }
}
/* una riga di mare (piano orizzontale): un texel ogni 2 pixel, texture 64x64 */
void sea_row(int y,s32 u,s32 v,s32 du,s32 dv,const u8*t){
  u16*p=fb+y*120;
  for(int n=0;n<120;n++){
    u32 c=t[((v>>10)&0xfc0)|((u>>16)&63)]; u+=du; v+=dv;
    *p++=c|(c<<8);
  }
}
/* sprite scalato: (x0,y0) angolo in alto a sinistra, dw x dh sullo schermo, 0 = trasparente */
void sprite(const u8*s,int sw,int sh,int x0,int y0,int dw,int dh,s32 stepx,s32 stepy){
  int xa=x0<0?0:x0, xb=x0+dw>240?240:x0+dw, ya=y0<0?0:y0, yb=y0+dh>160?160:y0+dh;
  while(xb>xa && (((xb-1-x0)*stepx)>>16)>=sw) xb--;
  while(yb>ya && (((yb-1-y0)*stepy)>>16)>=sh) yb--;
  s32 sy=(ya-y0)*stepy, ux0=(xa-x0)*stepx;
  for(int y=ya;y<yb;y++,sy+=stepy){
    const u8*row=s+(sy>>16)*sw; s32 ux=ux0;
    u16*p=fb+y*120+(xa>>1); int x=xa;
    if(x&1){ u32 a=row[ux>>16]; if(a) put1(p,1,a); p++; x++; ux+=stepx; }
    for(int n=(xb-x)>>1;n>0;n--,p++){
      u32 a=row[ux>>16]; ux+=stepx; u32 b=row[ux>>16]; ux+=stepx;
      if(a&&b) *p=a|(b<<8); else if(a) put1(p,0,a); else if(b) put1(p,1,b);
    }
    if((xb-x)&1){ u32 a=row[ux>>16]; if(a) put1(p,0,a); }
  }
}

/* lettera dei font: 0 trasparente, 1..3 colori dati da lut */
void glyph(int x,int y,int w,int h,const u8*g,u32 lut,int sc){
  if(sc==1){
    u32 c1=lut&255, c2=(lut>>8)&255, c3=(lut>>16)&255;
    u8 col[4]={0,c1,c2,c3};
    if(x<0||x+w>240)return;
    for(int j=0;j<h;j++,g+=w){
      int py=y+j; if(py<0||py>=160)continue;
      u16*p=fb+py*120+(x>>1); int i=0;
      if(x&1){ if(g[0]) put1(p,1,col[g[0]]); p++; i=1; }
      for(;i+1<w;i+=2,p++){ u32 a=g[i],b=g[i+1];
        if(a&&b) *p=col[a]|(col[b]<<8); else if(a) put1(p,0,col[a]); else if(b) put1(p,1,col[b]); }
      if(i<w && g[i]) put1(p,0,col[g[i]]);
    }
    return;
  }
  for(int j=0;j<h*sc;j++){
    int py=y+j; if(py<0||py>=160)continue;
    const u8*row=g+(j>>1)*w;
    for(int i=0;i<w*sc;i++){
      int px=x+i; u32 c=row[i>>1];
      if(c&&px>=0&&px<240){ u32 v=(lut>>((c-1)*8))&255; put1(fb+py*120+(px>>1),px&1,v); }
    }
  }
}
