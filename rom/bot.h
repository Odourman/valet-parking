#define PIX(x,y) (*(uint32_t*)((char*)p+(y)*pitch+4*(x))&0xffffff)
static int steer(void*p,int pitch,int f,FILE*log){
 static int last[6],anchor[6],t[6],evade,hold,game,ended,start,dir,clear,rounds;
 int ship=-1,target=-1,row=-1,enemy=-1,bullet=-1;
 for(int x=20;x<145;x++)if(PIX(x,198)){ship=x+3;break;}
 if(ship<0){
 if(game){ended++;game=0;fprintf(stderr,"end %d rounds=%d\n",f,rounds);}
 if(!start)start=f+62;
 return f>=start&&f<start+12?1:0;
 }
 start=0;game=1;
 for(int j=0;j<6;j++){
 int l=200,r=0;
 for(int y=33+j*20;y<41+j*20;y++)for(int x=23;x<137;x++){
 int v=PIX(x,y);
 if(v==0xa02784||v==0xeac254||v==0x86fd85||v==0xfd8685||v==0x79ddfb||v==0xfdfd48){
 if(x<l)l=x;if(x>r)r=x;}
 }
 if(l>r){t[j]=0;continue;}
 int pos=(l+r)/2;
 if(!t[j]||abs(last[j]-pos)>4){anchor[j]=pos;t[j]=1;}
 int speed=(pos-anchor[j])*(41-j*5)/t[j];
 if(speed>32)speed=32;if(speed< -32)speed=-32;
 if(t[j]++>17){anchor[j]=pos;t[j]=1;}
 last[j]=pos;row=j;target=pos+speed;
 }
 for(int y=154;y<193;y++)for(int x=20;x<146;x++){
 unsigned v=PIX(x,y);
 if(v==0xefa25b)enemy=x;
 if(v==0xeaeae9 && y<187 && PIX(x+2,y))bullet=x;
 }
 if(row>=0&&clear>30){rounds++;fprintf(stderr,"wave %d at %d\n",rounds+1,f);}
 if(row<0)clear++;else clear=0;
 if(target<0)target=80;
 if(target<31)target=31;if(target>131)target=131;
 if(!hold && (enemy>=0||bullet>=0)){
 int best=-10000;
 for(int u=32;u<=130;u+=2){
 int v=-abs(ship-u)-abs(target-u)/3;
 if(enemy>=0&&abs(u-enemy)<17)v-=300;
 if(bullet>=0&&abs(u-bullet)<19)v-=300;
 if(v>best){best=v;evade=u;}
 }
 hold=25;
 }
 if(hold==5 && (enemy>=0||bullet>=0))hold=10;
 if(hold){target=evade;hold--;}
 int k=1|(ship<target-1?4:ship>target+1?2:0);
 if(rounds>=5 && !ended && !getenv("RUN"))k=0;
 if(ended&&rounds>=5&& !getenv("RUN"))k=1;
 fprintf(log,"%d,%d,%d,%d,%d,%d,%d\n",f,ship,row,target,enemy,bullet,k);
 return k;
}
