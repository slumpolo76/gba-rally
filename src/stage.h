/* grafica di un circuito: tutto quello che usa la tavolozza di gioco */
#ifndef STAGE_H
#define STAGE_H
typedef struct { u8 spr; s16 d; } Obj;
extern const u16 OBJSTART_DESERT[],OBJSTART_FOREST[],OBJSTART_MOUNTAIN[],OBJSTART_LAKESIDE[];
extern const Obj OBJS_DESERT[],OBJS_FOREST[],OBJS_MOUNTAIN[],OBJS_LAKESIDE[];
typedef struct {
  const u8*texd,*panod,*shade,*col; const u16*pal; const Img*spr,*ban,*icon,*dial,*part; const u8*mini,*minixy;
  const u16*objstart; const Obj*objs; int ntex,theme;
} Gfx;
extern const Gfx GFX_DESERT,GFX_FOREST,GFX_MOUNTAIN,GFX_LAKESIDE;
#endif

/* l'elenco dei circuiti: per aggiungerne uno (fino a quattro e oltre) basta una riga in STAGES, in main.c */
typedef struct { const char*name; const Track*trk; const Gfx*gfx; const u8*menu; const u16*menupal; u8 bonus; } Stage;   /* bonus: si apre solo vincendo il circuito prima */
/* colori del circuito corrente (stesso ordine di COLS in art.py) */
#define C_(i) (GFX->col[i])
#define C_WHITE C_(0)
#define C_SAND_A C_(1)
#define C_SAND_B C_(2)
#define C_SAND_C C_(3)
#define C_GRASS_A C_(4)
#define C_GRASS_B C_(5)
#define C_RED_A C_(6)
#define C_RED_B C_(7)
#define C_DIRT_A C_(8)
#define C_DIRT_B C_(9)
#define C_WET_A C_(10)
#define C_WET_B C_(11)
#define C_DARK_A C_(12)
#define C_DARK_B C_(13)
#define C_BERM C_(14)
#define C_BERM_D C_(15)
#define C_CURB_R C_(16)
#define C_CURB_W C_(17)
#define C_ROCK C_(18)
#define C_ROCK_L C_(19)
#define C_SHADOW C_(20)
#define C_INK C_(21)
#define C_SKYTOP C_(22)
#define C_CHECK C_(23)
#define C_ASPH_A C_(24)
#define C_ASPH_B C_(25)
#define C_MUD_A C_(26)
#define C_MUD_B C_(27)
#define C_PLANK C_(28)
#define C_RIVER_A C_(29)
#define C_RIVER_B C_(30)
#define C_STONE C_(31)
