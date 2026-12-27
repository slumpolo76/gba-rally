/* Il minimo di libreria di supporto: divisioni e copie di memoria. */
typedef unsigned u; typedef unsigned long long ull;
__attribute__((section(".iwram.div"),used)) static u udiv(u n,u d,u*rem){
  u q=0,b=1; if(!d){*rem=n;return 0;}
  while(d<n && !(d&0x80000000u)){d<<=1;b<<=1;}
  while(b){ if(n>=d){n-=d;q|=b;} d>>=1;b>>=1; }
  *rem=n; return q;
}
u __aeabi_uidiv(u n,u d){u r;return udiv(n,d,&r);}
int __aeabi_idiv(int n,int d){u r,q=udiv(n<0?-(u)n:(u)n,d<0?-(u)d:(u)d,&r);return (n<0)^(d<0)?-(int)q:(int)q;}
ull __aeabi_uidivmod(u n,u d){u r,q=udiv(n,d,&r);return (ull)r<<32|q;}
ull __aeabi_idivmod(int n,int d){u r,q=udiv(n<0?-(u)n:(u)n,d<0?-(u)d:(u)d,&r);
  if((n<0)^(d<0))q=-q; if(n<0)r=-r; return (ull)r<<32|q;}
void __aeabi_memcpy(void*d,const void*s,u n){char*a=d;const char*b=s;while(n--)*a++=*b++;}
void __aeabi_memcpy4(void*d,const void*s,u n){__aeabi_memcpy(d,s,n);}
void __aeabi_memcpy8(void*d,const void*s,u n){__aeabi_memcpy(d,s,n);}
void __aeabi_memset(void*d,u n,int c){char*a=d;while(n--)*a++=c;}
void __aeabi_memclr(void*d,u n){__aeabi_memset(d,n,0);}
void __aeabi_memclr4(void*d,u n){__aeabi_memset(d,n,0);}
void __aeabi_memclr8(void*d,u n){__aeabi_memset(d,n,0);}
void*memcpy(void*d,const void*s,__SIZE_TYPE__ n){__aeabi_memcpy(d,s,n);return d;}
void*memset(void*d,int c,__SIZE_TYPE__ n){__aeabi_memset(d,n,c);return d;}
/* in modalita' ARM il compilatore usa UMULL, quindi non richiama se stesso */
ull __aeabi_lmul(ull a,ull b){return a*b;}
