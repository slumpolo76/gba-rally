#ifndef RACE_H
#define RACE_H
typedef signed char s8; typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16; typedef signed int s32;
#define U(v) ((s32)((v)*256))
#define NSEG 432
#define IZN 3200
extern const u16 IZ[IZN];
/* un circuito: percorso, fondo, note del navigatore, ingombri solidi */
typedef struct {
  const s32*tx,*tz,*ty; const s16*th; const u8*zone,*surf;
  const s8*notevox; const s16*noteseg; const u8*noteic; int nnote;
  const u16*solstart; const s16*sold,*solr;
  int jump,cp1,cp2,halfw,tstart,tcheck,ease;   /* ease: quanto vanno piu' piano gli avversari */
  const s16*wl,*wr;                            /* limite a sinistra e a destra, tratto per tratto */
} Track;
extern const Track TRK_DESERT,TRK_FOREST,TRK_MOUNTAIN,TRK_LAKESIDE;
extern const Track*TRK;
#define TX (TRK->tx)
#define TZ (TRK->tz)
#define TY (TRK->ty)
#define TH (TRK->th)
#define ZONE (TRK->zone)
#define SURF (TRK->surf)
#define NOTEVOX (TRK->notevox)
#define NOTESEG (TRK->noteseg)
#define NOTEIC (TRK->noteic)
#define NNOTE (TRK->nnote)
#define SOLSTART (TRK->solstart)
#define SOLD (TRK->sold)
#define SOLR (TRK->solr)
#define JUMPSEG (TRK->jump)
enum { SF_DIRT, SF_WATER, SF_ASPHALT, SF_MUD, SF_WOOD };
#define SEGL 1024                  /* 4 unita' in 8.8 */
#define TRACKL (NSEG*SEGL)
#define HALFW (TRK->halfw)
#define CARL_ U(4.0)               /* ingombro di una vettura: lunghezza e larghezza */
#define CARW_ U(2.7)
#define HITW_ U(2.38)              /* larghezza per gli urti: quella dell'auto disegnata */
#define NCAR 15
#define WRC_SKILL 49900            /* la WR-C avversaria (c[1]): parte in testa ed e' la piu' veloce */
#define LAPS 3
#define T_START (TRK->tstart)      /* tempo alla partenza, in passi da 1/60 */
#define T_CHECK (TRK->tcheck)      /* aggiunto a ogni checkpoint */
typedef struct {
  s32 s,d,v;          /* distanza percorsa (8.8, non si riavvolge), scostamento, velocita' (16.16 per passo) */
  s32 psi,dir;        /* muso e traiettoria rispetto alla strada, 16.16, 1024 = giro */
  s32 h,vh;           /* altezza sul salto (8.8) */
  s32 kd;             /* spinta laterale di un urto, si smorza da sola */
  int gear,drift,braking,lane,skill,color,finish;
} Car;
typedef struct {
  Car c[NCAR];        /* c[0] = giocatore */
  int t,count,ev,left,over,lap,cp,manual,lapstart,best,note,noteT,wet,solidT,turbo;              /* solidT: l'urto e' appena avvenuto, non si ripaga */
} Race;
enum { K_A=1,K_B=2,K_SEL=4,K_START=8,K_RIGHT=16,K_LEFT=32,K_UP=64,K_DOWN=128,K_R=256,K_L=512 };
enum { EV_BEEP=1, EV_GO=2, EV_HIT=4, EV_CHECK=8, EV_FINALLAP=16, EV_END=32, EV_OVER=64, EV_NOTE=128, EV_WATER=256, EV_LAND=512 };
extern const s16 SIN[1024];
#define SN(a) SIN[(a)&1023]
#define CS(a) SIN[((a)+256)&1023]
extern int LEVEL;   /* 0 easy, 1 medium, 2 hard */
void race_reset(Race*,int manual);
void race_step(Race*,int keys,int pressed);
int race_pos(const Race*);
int ai_keys(const Race*);
void track_point(s32 s,s32 d,s32*x,s32*y,s32*z,int*h);
int track_curve(int seg);
#endif
