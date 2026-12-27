#ifndef AUDIO_H
#define AUDIO_H
enum { SFX_MOVE,SFX_SELECT,SFX_BACK,SFX_BEEP,SFX_GO,SFX_LAP,SFX_FINISH,SFX_TURBO,SFX_CRASH,SFX_N };
void snd_init(void);
void snd_sfx(int id);
void snd_engine(int step,int vol);   /* step 8.8 sul campione del motore, volume 0..64 */
void snd_skid(int vol);
void snd_music(int on);              /* (ri)parte dall'inizio oppure tace */
enum { V_3,V_2,V_1,V_GO,V_CHECK,V_FINALLAP,V_FINISH,V_GAMEOVER,V_LONG_EASY_R,V_EASY_L,V_MEDIUM_R,V_WATER,V_HAIRPIN_R,V_EASY_R,V_MEDIUM_L,V_OVER_JUMP,V_LONG_MEDIUM_R,V_HARD_L,V_EASY_R_FINISH,V_CAUTION_TUNNEL,V_MEDIUM_RIGHT_TIGHTENS,V_OVER_BRIDGE,V_HAIRPIN_LEFT,V_HARD_HAIRPIN_RIGHT,V_TUNNEL_EASY_LEFT,V_HARD_RIGHT,V_FLAT_OUT,V_EASY_RIGHT_FLAT_OUT,V_WATER_MEDIUM_LEFT,V_HARD_RIGHT_MAYBE,V_N };
void snd_say(int id);                /* una voce alla volta; la successiva aspetta il suo turno */
void snd_hush(void);
#endif
