// 《眼里有灯》。按时间线的实际画格在竖屏画面上标出同机位的两次演算。
static void head(NSString* value,int y,float appear){
 if(appear<=0)return;
 CGContextSaveGState(c);
 CGContextSetAlpha(c,appear);
 gr(y-200,y+255,0.,.49,0x1b0c08);
 glyphShade(13.,.87,2.);
 type(value,540.,y+10.*(1.-appear),61.,Min,6.,warm);
 double len=83.*appear;
 line(540.-len-33,y+83.,507,y+83.,light,.72,1.6);
 line(573,y+83.,573+len,y+83.,light,.72,1.6);
 seal(540.,y+83.,13.,.96,.33*appear);
 CGContextRestoreGState(c);
}
static void markSide(NSString* v,double y,bool old){
 CGContextSaveGState(c);
 int accent=old?0xe7dcc1:0xf8d287;int color=old?0x1d1815:0x78291b;
 fill(56,y-32,134,64,color,.82);
 fill(56,y-32,3.,64,accent,.94);
 type(v,123,y,36,Min,4,old?0xf4ebd7:0xffe8b9);
 CGContextRestoreGState(c);
}
static void compareStrip(int f,int first,int stop,NSString* copy,bool slowed){
 // 把说明放在两格之间。两个动作区保持干净。
 for(int i=0;i<2;i++){
  CGContextSaveGState(c);
  CGContextClipToRect(c,CGRectMake(0,H*(1-i)/2,W,H/2));
  if(i==0)gr(768.,960,0,.77,0x211511);
  else gr(960.,1147,.75,0,0x211511);
  CGContextRestoreGState(c);
 }
 double p=go(f,first,stop-1);
 markSide(@"修前",136,true);
 markSide(@"修后",1096,false);
 CGContextSaveGState(c);glyphShade(11,.92,2);
 type(copy,540,958,46,Min,4,0xffedc8);
 if(slowed)type(@"半速",1008,136,34,Cn,3.,0xffedc8,.96,1.);
 CGContextRestoreGState(c);
 double xleft=540-copy.length*25.-44.,xright=1080.-xleft;
 line(64.,960.,xleft,960.,light,.82,1.6);
 line(xright,960.,1016.,960.,light,.82,1.6);
 seal(xleft-6,960.,9.,1.,p*1.1);
 seal(xright+6,960.,9.,1.,p*1.1);
}
static void pointer(int f){
 static const double cy[]={419,419,420,420,421,421,422,423,424,424,426,426,426,426,426,425,425,425,425};
 int n=clamp((f-197)/2,0,18);
 double a=gate(f,198,234,6,8),radius=70+25*(1.-go(f,198,205));
 if(a<.01)return;
 CGContextSaveGState(c);
 for(int k:{0,960}){
  double cx=217.,y=cy[n]+k;
  glyphShade(4,.59,2.);
  circle(cx,y,radius,0xffedb3,a*.93,2.9);
  line(cx-1,y-radius-35,cx+1,y-radius-35,0xffedb3,a,6.);
  line(cx,y-radius-33,cx,y-radius-9,0xffedb3,a*.93,2.);
 }
 CGContextRestoreGState(c);
}
static void printStory(int f){
 if(f<42)head(@"先看她的眼睛",1470,1-go(f,34,42));
 if(f>=42&&f<109)compareStrip(f,42,109,@"窗光回到眼里",false);
 if(f>=129&&f<197)head(@"再看她的嘴角",1470,gate(f,129,197,8,6));
 if(f>=197&&f<249)compareStrip(f,197,249,@"收掉嘴角那道细线",true);
 if(f>=198&&f<=234)pointer(f);
 if(f>=279){
  float a=gate(f,279,359,16,12);
  CGContextSaveGState(c);CGContextSetAlpha(c,a);
  gr(865,1558,0.,.72,0x21100a);
  glyphShade(8.,.69,5);
  type(@"眼里有灯",540,1320+20.*(1.-a),102,Min,13.,warm);
  seal(540.,1435.,13.,.84,f*.004);
  line(367,1435,503,1435,light,.7,1.5);line(577,1435,713,1435,light,.7,1.5);
  type(@"花过虹桥  ·  人物特写",540,1522,42,Min,6.,0xffdfac);
  type(@"角色设定与歌声含 AI 生成内容",540,1623,27,Thin,2.,warm,.9);
  CGContextRestoreGState(c);
 }
}
int main(int argc,char**argv){@autoreleasepool{
 cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
 vector<int> frames;
 if(argc>1){ifstream f(argv[1]);int n;while(f>>n)frames.push_back(n);}
 if(frames.empty())for(int n=0;n<360;n++)frames.push_back(n);
 for(int f:frames){@autoreleasepool {
  if(fread(pix.data(),1,pix.size(),stdin)!=pix.size())return 12;
  c=CGBitmapContextCreate(pix.data(),W,H,8,4*W,cs,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
  if(!c)return 24;
  CGContextSetAllowsAntialiasing(c,true);
  CGContextSetShouldSmoothFonts(c,true);printStory(f);CGContextFlush(c);
  if(fwrite(pix.data(),1,pix.size(),stdout)!=pix.size())return 22;
  CGContextRelease(c);
 }}
 CGColorSpaceRelease(cs);return 0;
}}