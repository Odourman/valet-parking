// Independent 6502 timing model for the official opcode subset in this cartridge.
// Inputs are electrical joystick states. TIA overlap is computed from raster-line masks.
// This is a cycle/collision audit, not a video or sound emulator.
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cassert>
#include <cstring>
using namespace std;
using B=unsigned char;
B rom[16384],m[256],a,x,y,s=255,k,r[64],cx[16];
int pc=0xfffc,bank,dec,c,z,n,v,fr=-1,start=-1,sp=255,vis,vs,maxt,delta,load,maxO,maxV,worst,first=1;
long long ts,deadline;
FILE*keys,*csv;
int regmax[64],regmin[64],emitted[64];
int fetch(){return rom[bank*4096+(pc++&4095)];}
int word(){int l=fetch();return l+256*fetch();}
int nz(B t){n=t&128;z=!t;return t;}
void branch(int b){signed char d=fetch();if(b){ts+=1+((pc>>8)!=((pc+d)>>8));pc+=d;}}
void add(int t){int u=a+t+c;if(dec){if((a&15)+(t&15)+c>=10)u+=6;if(u>=160)u+=96;}c=u>255;a=nz(u);}
void cmp(int l,int t){c=l>=t;nz(l-t);}
int rd(int q){
 if(q>=0xf000){if(q>=0xfff6&&q<=0xfff9)bank=q-0xfff6;return rom[bank*4096+(q&4095)];}
 if(q==0x280)return 255^((k&2?64:0)|(k&4?128:0)|(k&8?16:0));
 if(q==0x282)return 255^((k&16?2:0)|(k&32?1:0));
 if(q==0x284){if(first){int t=ts-load;if(r[1]&2&&bank==0)maxO=max(maxO,t);else maxV=max(maxV,t);first=0;}assert(ts<deadline+64);return ts>=deadline?0:1;}
 if(q==12)return k&1?0:128;
 if(q<16)return cx[q];
 return m[q&255];
}
int idx(int t,int i){ts+=2+((t&255)+i>=256);return rd(t+i);}
bool bit(int p,int left,int pos){return pos>=left&&pos<left+8&&(p&(128>>(pos-left)));}
void overlap(){
 if(r[1]&2)return;
 int scale=(r[5]&7)==5?2:1; int p1=m[155]<6?m[160+m[155]]+27:m[136]+(scale==2?1:0),p0=m[140]+3; auto P1=[&](int pos){return pos>=p1&&pos<p1+8*scale&&(r[28]&(128>>((pos-p1)/scale)));};
 for(int u=0;u<2;u++){
 int b=m[138]+2+u,e=m[142]+2+u;
 if(r[29]&2){if(P1(b))cx[0]|=128;if(bit(r[27],p0,b))cx[0]|=64;}
 if((r[30]&2)&&P1(e))cx[1]|=64;
 }
 for(int u=0;u<8;u++)if(bit(r[27],p0,p0+u)&&P1(p0+u))cx[7]|=128;
}
void wr(int q,int t){
 if(q==0x296){load=ts;deadline=ts+(t-1)*64+1;first=1;return;}
 if(q>=128){m[q]=t;return;}
 if(vis&&bank==3&&q<64){
  int cc=ts%76;
  if(!emitted[q]++)regmin[q]=cc;
  regmin[q]=min(regmin[q],cc);regmax[q]=max(regmax[q],cc);
 }
 if(q==2){
 if(vis&&bank>=2)worst=max(worst,int(ts%76));
 overlap();ts=(ts+75)/76*76;return;
 }
 if(q==0x2c)memset(cx,0,16);
 if(q==1){vis=!(t&2);
 if(vis&&fr>=0&&csv){
  fprintf(csv,"%d",fr);
  for(int j=128;j<224;j++)fprintf(csv,",%d",m[j]);
  fprintf(csv,"\n");
 }
}
 if(q==0&&t==2){
 int line=ts/76;
 if(fr>=0&&line-start!=262){fprintf(stderr,"raster error %d %d bank=%d\n",fr,line-start,bank);exit(2);}
 start=line;fr++;
 int b=fgetc(keys);if(b<0){
 if(getenv("REGISTERS"))for(int i=0;i<64;i++)if(emitted[i])printf("$%02x %d %d %d\n",i,regmin[i],regmax[i],emitted[i]);
 printf("frames=%d maxStack=%d maxOverscanToPoll=%d maxBlankToPoll=%d maxVisibleWSYNC=%d score=%02x%02x\n",fr,255-sp,maxO,maxV,worst,m[135],m[134]);exit(0);}
 k=b;
 if(getenv("SAT")&&fr==80){m[134]=0x95;m[135]=0x99;}
 if(getenv("HARD")&&fr==80)m[132]=12;
 }
 r[q&63]=t;
}
int main(int argc,char**argv){
 FILE*f=fopen("game.bin","rb");assert(fread(rom,1,16384,f)==16384);keys=fopen(argv[1],"rb");bank=atoi(argv[2]);pc=word();
 if(argc>3)csv=fopen(argv[3],"w");
 for(;;){
 int op=fetch(),q,t;ts+=2;
 switch(op){
 case 0x78:case 0xea:break;case 0xd8:dec=0;break;case 0xf8:dec=1;break;
 case 0x18:c=0;break;case 0x38:c=1;break;case 0x9a:s=x;break;
 case 0xe6:q=fetch();nz(++m[q]);ts+=3;break;case 0xc6:q=fetch();nz(--m[q]);ts+=3;break;
 case 0xaa:x=nz(a);break;case 0xa8:y=nz(a);break;case 0x8a:a=nz(x);break;
 case 0xca:nz(--x);break;case 0xe8:nz(++x);break;case 0x88:nz(--y);break;case 0xc8:nz(++y);break;
 case 0xa9:a=nz(fetch());break;case 0xa2:x=nz(fetch());break;case 0xa0:y=nz(fetch());break;
 case 0xa5:ts++;a=nz(rd(fetch()));break;case 0xa6:ts++;x=nz(rd(fetch()));break;case 0xa4:ts++;y=nz(rd(fetch()));break;
 case 0xad:ts+=2;a=nz(rd(word()));break;case 0xb5:ts+=2;a=nz(rd(fetch()+x));break;case 0xb4:ts+=2;y=nz(rd((fetch()+x)&255));break;case 0xd6:q=(fetch()+x)&255;nz(--m[q]);ts+=4;break;
 case 0xbd:a=nz(idx(word(),x));break;case 0xbe:x=nz(idx(word(),y));break;case 0xb9:a=nz(idx(word(),y));break;
 case 0xb1:q=fetch();ts++;a=nz(idx(m[q]+256*m[q+1],y));break;
 case 0x85:ts++;wr(fetch(),a);break;case 0x86:ts++;wr(fetch(),x);break;case 0x84:ts++;wr(fetch(),y);break;
 case 0x95:ts+=2;wr(fetch()+x,a);break;case 0x8d:ts+=2;wr(word(),a);break;
 case 0x29:nz(a&=fetch());break;case 0x25:ts++;nz(a&=rd(fetch()));break;
 case 0x49:nz(a^=fetch());break;case 0x45:ts++;nz(a^=rd(fetch()));break;
 case 0x05:ts++;nz(a|=rd(fetch()));break;case 0x19:nz(a|=idx(word(),y));break;
 case 0x0a:c=a>>7;nz(a<<=1);break;case 0x4a:c=a&1;nz(a>>=1);break;
 case 0x69:add(fetch());break;case 0x65:ts++;add(rd(fetch()));break;case 0x7d:add(idx(word(),x));break;
 case 0xe9:add(255-fetch());break;case 0xe5:ts++;add(255-rd(fetch()));break;case 0xfd:add(255-idx(word(),x));break;
 case 0xc9:cmp(a,fetch());break;case 0xc5:ts++;cmp(a,rd(fetch()));break;
 case 0xe0:cmp(x,fetch());break;case 0xe4:ts++;cmp(x,rd(fetch()));break;case 0xc0:cmp(y,fetch());break;
 case 0x24:case 0x2c:ts+=op==0x24?1:2;t=rd(op==0x24?fetch():word());z=!(t&a);n=t&128;v=t&64;break;
 case 0xf0:branch(z);break;case 0xd0:branch(!z);break;case 0x10:branch(!n);break;case 0x30:branch(n);break;
 case 0x90:branch(!c);break;case 0xb0:branch(c);break;case 0x50:branch(!v);break;
 case 0x4c:pc=word();ts++;break;
 case 0x48:m[s--]=a;ts++;break;case 0x68:a=nz(m[++s]);ts+=2;break;
 case 0x20:t=word();m[s--]=(pc-1)>>8;m[s--]=pc-1;pc=t;ts+=4;break;
 case 0x60:pc=m[++s];pc+=256*m[++s]+1;ts+=4;break;
 default:fprintf(stderr,"unknown %02x @%04x\n",op,pc-1);return 1;
 }
 sp=min(sp,int(s));assert(s>=224);
 }
}
