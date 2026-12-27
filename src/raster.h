extern u16 *fb;
void fill_span(int y,int a,int b,u32 c);
void draw_poly(const s32*v,int n,const u8*tex,u32 color);
void sea_row(int y,s32 u,s32 v,s32 du,s32 dv,const u8*t);
void sprite(const u8*s,int sw,int sh,int x0,int y0,int dw,int dh,s32 stepx,s32 stepy);
void glyph(int x,int y,int w,int h,const u8*g,u32 lut,int sc);
