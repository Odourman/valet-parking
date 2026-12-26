// Fixed host scheduling for the Stella main thread. The emulated CPU and TV clock are unmodified.
#include <time.h>
#include <sys/syscall.h>
static long host=10000000000L;
static int mainthread(void){return getpid()==syscall(SYS_gettid);}
long _ZNSt6chrono3_V212steady_clock3nowEv(void){
 if(mainthread())return host+=1000;
 long(*next)(void)=real(_ZNSt6chrono3_V212steady_clock3nowEv);
 return next();
}
int nanosleep(const struct timespec*t,struct timespec*rem){
 if(mainthread()){host+=t->tv_sec*1000000000L+t->tv_nsec;return 0;}
 int(*next)(const struct timespec*,struct timespec*)=real(nanosleep);
 return next(t,rem);
}
long _ZNSt6chrono3_V212system_clock3nowEv(void){
 if(mainthread())return 1800000000000000000L+(host+=1000);
 long(*next)(void)=real(_ZNSt6chrono3_V212system_clock3nowEv);
 return next();
}
#include <sys/time.h>
int gettimeofday(struct timeval*tv,void*tz){
 if(mainthread()){host+=1000;tv->tv_sec=1800000000+host/1000000000;tv->tv_usec=host/1000%1000000;return 0;}
 int(*next)(struct timeval*,void*)=real(gettimeofday);
 return next(tv,tz);
}
