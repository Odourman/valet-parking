#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <unistd.h>
#include <string.h>
#define real(name) dlsym(RTLD_NEXT,#name)
#include "bot.h"
static int frame,prev,keys;
static FILE *out,*in;
int SDL_PollEvent(unsigned char *e){
 int (*poll)(unsigned char*)=real(SDL_PollEvent);
 if(poll(e)) return 1;
 if(e && prev!=keys){
 int i=__builtin_ctz(prev^keys);prev^=1<<i;
 int down=prev>>i&1,sc[]={44,80,79,82,58,59};
 memset(e,0,56);*(int*)e=down?768:769;e[12]=down;*(int*)(e+16)=sc[i];*(int*)(e+20)=i?1073741824+sc[i]:32;return 1;}
 return 0;
}
int SDL_UpdateTexture(void*t,int*r,void*p,int pitch){
 int (*fn)(void*,int*,void*,int)=real(SDL_UpdateTexture);
 int w,h;int (*q)(void*,void*,void*,int*,int*)=real(SDL_QueryTexture);q(t,0,0,&w,&h);
 if(frame<4)fprintf(stderr,"frame %d tex %d %d pitch %d rect %d %d\n",frame,w,h,pitch,r?r[2]:0,r?r[3]:0);
 if(w==363){static FILE *st;if(!st)st=fopen("stats","wb");for(int j=0;j<18;j++){unsigned m=0;for(int x=0;x<30;x++)m=m*2+!!PIX(x,j);fwrite(&m,4,1,st);}fflush(st);}
 if(w==160){
 if(!frame){in=fopen("input","rb");out=fopen("pixels","wb");}
 int k=fgetc(in);if(k<0){fclose(out);_exit(0);}if(getenv("BOT")){static FILE*log,*keysfile;if(!log){log=fopen("bot.csv","w");keysfile=fopen("keys","wb");}k=steer(p,pitch,frame,log)|(getenv("RUN")?k:0);fputc(k,keysfile);fflush(keysfile);fflush(log);}keys=k;
 if(!getenv("FAST")||frame%atoi(getenv("FAST"))==0)for(int j=0;j<h;j++)fwrite(p+j*pitch,4,160,out);
 frame++;}
 return fn(t,r,p,pitch);
}
typedef struct {int rate;unsigned short format;unsigned char channels,silence;unsigned short samples,padding;unsigned size;void(*cb)(void*,unsigned char*,int);void*data;} Spec;
static void (*cb)(void*,unsigned char*,int);
static void capture(void*d,unsigned char*b,int n){
 cb(d,b,n);static FILE*f;if(!f)f=fopen("pcm","wb");fwrite(b,1,n,f);fflush(f);
}
unsigned SDL_OpenAudioDevice(void*n,int c,Spec*des,Spec*got,int flags){
 unsigned(*fn)(void*,int,Spec*,Spec*,int)=real(SDL_OpenAudioDevice);
 Spec local=*des;
 cb=des->cb;local.cb=capture;
 unsigned id=fn(n,c,&local,got,flags);
 if(got)fprintf(stderr,"audio %d %x %d %d\n",got->rate,got->format,got->channels,got->samples);
 return id;
}
