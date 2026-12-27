/* Direct Sound: FIFO A = musica letta direttamente dalla cartuccia, FIFO B = effetti e voci mescolati a ogni VBlank.
   Timer 0 a 18157 Hz, 304 campioni a fotogramma. La musica si abbassa mentre qualcuno parla. */
#include "race.h"
#include "audio.h"
#define REG(a) (*(volatile u16*)(a))
#define REG32(a) (*(volatile u32*)(a))
#define N 304
#define D(n) extern const signed char pcm_##n[],pcm_##n##_end[];
D(engine) D(skid) D(move) D(select) D(back) D(beep) D(go) D(lap) D(finish) D(turbo) D(crash)
D(music) D(ann_3) D(ann_2) D(ann_1) D(ann_go) D(ann_checkpoint) D(ann_final_lap) D(ann_finish) D(ann_gameover)
D(nav_long_easy_right) D(nav_easy_left) D(nav_medium_right) D(nav_caution_water) D(nav_hairpin_right)
D(nav_easy_right) D(nav_medium_left) D(nav_over_jump) D(nav_long_medium_right) D(nav_caution_hard_left) D(nav_easy_right_finish)
D(nav_caution_tunnel) D(nav_medium_right_tightens) D(nav_over_bridge) D(nav_hairpin_left) D(nav_hard_hairpin_right) D(nav_tunnel_easy_left) D(nav_hard_right) D(nav_flat_out)
D(nav_easy_right_flat_out) D(nav_water_medium_left) D(nav_hard_right_maybe)
#define S(n) {pcm_##n,pcm_##n##_end}
static const struct { const signed char*a,*b; } SFX[SFX_N]={S(move),S(select),S(back),S(beep),S(go),S(lap),S(finish),S(turbo),S(crash)};
static const struct { const signed char*a,*b; } VOX[V_N]={S(ann_3),S(ann_2),S(ann_1),S(ann_go),S(ann_checkpoint),S(ann_final_lap),
  S(ann_finish),S(ann_gameover),S(nav_long_easy_right),S(nav_easy_left),S(nav_medium_right),S(nav_caution_water),S(nav_hairpin_right),
  S(nav_easy_right),S(nav_medium_left),S(nav_over_jump),S(nav_long_medium_right),S(nav_caution_hard_left),S(nav_easy_right_finish),
  S(nav_caution_tunnel),S(nav_medium_right_tightens),S(nav_over_bridge),S(nav_hairpin_left),S(nav_hard_hairpin_right),S(nav_tunnel_easy_left),S(nav_hard_right),S(nav_flat_out),
  S(nav_easy_right_flat_out),S(nav_water_medium_left),S(nav_hard_right_maybe)};
static struct { const signed char*p,*end; } vox;
static volatile int queued=-1,musicon,restart;
static int left;
static signed char buf[2][N] __attribute__((aligned(4)));
static struct { const signed char*p,*end; } voice[3];
static volatile int estep=256,evol,svol;
static int next;
static u32 epos,spos;
void snd_sfx(int id){
  int v=0;
  if(id>=SFX_BEEP) v=(id==SFX_CRASH)?2:1;
  voice[v].p=0; voice[v].end=SFX[id].b; voice[v].p=SFX[id].a;
}
void snd_engine(int step,int vol){ estep=step; evol=vol; }
void snd_skid(int vol){ svol=vol; }
static void speak(int id){ vox.p=0; vox.end=VOX[id].b; vox.p=VOX[id].a; }
void snd_say(int id){ if(vox.p) queued=id; else speak(id); }
void snd_hush(void){ queued=-1; vox.p=0; }
void snd_music(int on){ musicon=on; restart=1; }
static void mix(signed char*out){
  u32 e=epos,s=spos; int es=estep,ev=evol,sv=svol;
  static int evs,svs;                     /* volumi smussati, senza scatti */
  evs+=(ev-evs+(ev>evs?3:0))>>2; svs+=(sv-svs+(sv>svs?3:0))>>2;
  const signed char*p0=voice[0].p,*p1=voice[1].p,*p2=voice[2].p;
  const signed char*z0=voice[0].end,*z1=voice[1].end,*z2=voice[2].end;
  const signed char*q=vox.p,*qz=vox.end;
  if(q) ev>>=1;
  for(int i=0;i<N;i++){
    int x=pcm_engine[(e>>8)&4095]*evs + pcm_skid[s&8191]*svs;
    e+=es; s++;
    if(p0){ x+=*p0++ *64; if(p0>=z0)p0=0; }
    if(p1){ x+=*p1++ *56; if(p1>=z1)p1=0; }
    if(p2){ x+=*p2++ *56; if(p2>=z2)p2=0; }
    if(q){ x+=*q++ *68; if(q>=qz)q=0; }
    x>>=6; if(x>127)x=127; if(x<-128)x=-128;
    out[i]=x;
  }
  epos=e; spos=s; voice[0].p=p0; voice[1].p=p1; voice[2].p=p2; vox.p=q;
  if(!q && queued>=0){ speak(queued); queued=-1; }
}
static void isr(void){
  REG(0x04000202)=1; REG(0x03007FF8)|=1;
  if(restart||(musicon&&--left<=0)){
    restart=0; REG(0x040000C6)=0;
    if(musicon){ left=(pcm_music_end-pcm_music)/N; REG32(0x040000BC)=(u32)pcm_music; REG(0x040000C6)=0xB600; }
  }
  REG(0x04000082)=vox.p?0x3308:0x330C;
  REG(0x040000D2)=0; REG32(0x040000C8)=(u32)buf[next]; REG(0x040000D2)=0xB600;
  next^=1;
  mix(buf[next]);
}
void snd_init(void){
  REG(0x04000084)=0x80;
  REG(0x04000082)=0xBB0C;                 /* A e B al 100%, su entrambi i canali, timer 0 */
  REG32(0x040000C0)=0x040000A0; REG32(0x040000CC)=0x040000A4;
  REG(0x04000100)=65536-924; REG(0x04000102)=0x80;
  *(void(**)(void))0x03007FFC=isr;
  REG(0x04000004)|=8; REG(0x04000200)=1; REG(0x04000208)=1;
}
