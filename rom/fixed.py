from pathlib import Path
s=Path('tap.c').read_text().replace('static int frame','static void pump(void);\nstatic int frame').replace(' frame++;',' pump(); frame++;').replace('unsigned SDL_OpenAudioDevice','''static void *context;
static void silent(void*d,unsigned char*b,int n){memset(b,0,n);}
static void pump(void){
 static int n;
 unsigned char buf[4096]={0};
 n+=800;
 while(n>=512&&cb){capture(context,buf,4096);n-=512;}
}
unsigned SDL_OpenAudioDevice''').replace('local.cb=capture','context=des->data;local.cb=silent')
Path('fixed.c').write_text(s+'\n#include "clock.c"\n')
