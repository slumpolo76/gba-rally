#ifndef ART_H
#define ART_H
typedef struct { int h,space; const unsigned char*data; const unsigned short*off; const unsigned char*w; } Font;
typedef struct { const unsigned char*p; unsigned short w,h; short ww,wh; } Img;
extern const u16 PALETTE_DESERT[];
#define SP_GANTRY 0
#define SP_CHECK 1
#define SP_ARCH 2
#define SP_CLIFFL 3
#define SP_CLIFFR 4
#define SP_ROCKA 5
#define SP_ROCKB 6
#define SP_ROCKC 7
#define SP_ROCKD 8
#define SP_PALMA 9
#define SP_PALMB 10
#define SP_PALMC 11
#define SP_ACACIAA 12
#define SP_ACACIAB 13
#define SP_SHRUB 14
#define SP_GRASS 15
#define SP_LOG 16
#define SP_STAND 17
#define SP_TOWER 18
#define SP_BOARD0 19
#define SP_BOARD1 20
#define SP_BOARD2 21
#define SP_BOARD3 22
#define SP_TYRES 23
#define SP_FANS 24
#define SP_ARROWL 25
#define SP_ARROWR 26
#define SP_CHEVL 27
#define SP_CHEVR 28
#define SP_WARN 29
#define SP_HAIR 30
#define SP_HELI0 31
#define SP_HELI1 32
#define SP_HELI2 33
#define SP_BIRD0 34
#define SP_BIRD1 35
#define SP_BIRD2 36
extern const Img INCAR[];
extern const u16 PALETTE_FOREST[];
#define SF_GANTRY 0
#define SF_CHECK 1
#define SF_BGATE 2
#define SF_PINE 3
#define SF_PINEM 4
#define SF_OAK 5
#define SF_BIRCH 6
#define SF_TRUNK 7
#define SF_BUSH 8
#define SF_TREELINE 9
#define SF_LOGS 10
#define SF_CHALET 11
#define SF_HOUSE 12
#define SF_BARN 13
#define SF_STAND 14
#define SF_TENT 15
#define SF_WALL 16
#define SF_RAIL 17
#define SF_FENCE 18
#define SF_CAUTION 19
#define SF_HAIR 20
#define SF_CHEVR 21
#define SF_CHEVL 22
#define SF_PILE 23
#define SF_FANS 24
#define SF_MARSHAL 25
#define SF_PHOTO 26
#define SF_TYRES 27
#define SF_ARROWL 28
#define SF_ARROWR 29
#define SF_BOARD0 30
#define SF_BOARD1 31
#define SF_BOARD2 32
#define SF_BOARD3 33
extern const u16 PALETTE_MOUNTAIN[];
#define SM_GANTRY 0
#define SM_CHECK 1
#define SM_PINE 2
#define SM_SPINE 3
#define SM_PINES 4
#define SM_DEAD 5
#define SM_SCRUB 6
#define SM_BOULDER 7
#define SM_CRAG 8
#define SM_STAND 9
#define SM_TOWER 10
#define SM_TYRES 11
#define SM_BILLA 12
#define SM_BILLB 13
#define SM_ARROWR 14
#define SM_ARROWL 15
#define SM_CHEVR 16
#define SM_CHEVL 17
#define SM_D100 18
#define SM_D50 19
#define SM_FALLS 20
#define SM_NARROW 21
#define SM_FANS 22
#define SM_MARSHAL 23
#define SM_PHOTO 24
#define SM_MEDIC 25
extern const u16 PALETTE_LAKESIDE[];
#define SL_GANTRY 0
#define SL_CHECK 1
#define SL_BOATHOUSE 2
#define SL_CHALET 3
#define SL_PAVILION 4
#define SL_TOWER 5
#define SL_DOCK 6
#define SL_GAZEBO 7
#define SL_WILLOW 8
#define SL_PINE 9
#define SL_SHRUB 10
#define SL_BIRCH 11
#define SL_REEDS 12
#define SL_LOG 13
#define SL_CAUTION 14
#define SL_CHEVR 15
#define SL_CHEVL 16
#define SL_D100 17
#define SL_D50 18
#define SL_BILL 19
#define SL_BARRIER 20
#define SL_FENCE 21
#define SL_STAND 22
#define SL_FANS 23
#define SL_MARSHAL 24
#define SL_CAMERA 25
#define SL_BUOYS 26
#define SL_TYRES 27
extern const u8 CARFOOT[];
extern const u8 RIVFOOT[];
extern const u8 CARPL[];
extern const u8 CARBIG[];
extern const u8 CARSMALL[];
extern const u8 CARTURN[];
extern const u8 DUST[];
extern const u8 SPLASH[];
extern const u16 OBJPAL[];
extern const u16 CAR3PAL[];
extern const u16 CAR4PAL[];
extern const u16 SPL_RPOS[];
extern const u8 SPL_RCOL[];
extern const u16 SPL_GPOS[];
extern const u8 SPL_GCOL[];
extern const u16 SPL_VPOS[];
extern const u8 SPL_VCOL[];
extern const u16 SPL_N[];
extern const Font F_BIG;
extern const Font F_MENU;
extern const Font F_SMALL;
extern const u8 SCR_TITLE[];
extern const u16 PAL_TITLE[];
extern const u8 LOGOIMG[];
#define LOGOW 170
#define LOGOH 126
extern const u8 SCR_MENU[];
extern const u16 PAL_MENU[];
extern const u8 SCR_HELP[];
extern const u16 PAL_HELP[];
extern const u8 SCR_BG[];
extern const u8 SCR_MENUF[];
extern const u16 PAL_MENUF[];
extern const u8 SCR_MENUM[];
extern const u16 PAL_MENUM[];
extern const u8 SCR_MENUL[];
extern const u16 PAL_MENUL[];
extern const u8 SCR_UNLOCK[];
extern const u16 PAL_UNLOCK[];
extern const u8 SCR_PASS[];
extern const u16 PAL_PASS[];
extern const u16 UIPAL[];
#define ST_WHITE 241
#define ST_GOLD 244
#define ST_CYAN 247
#define ST_PINK 250
#define UI_OUT 240
#define UI_PANEL 253
#define UI_PANEL2 254
#define UI_RED 255
#endif
