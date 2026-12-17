import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lens import *
S=setup('花娘 · 回眸',10,res=(1920,1080));S.frame_start=1;S.frame_end=168
act=actor(0);lvl=act.eyeLevel
col=palette(os.getenv('LIGHT','琥珀'),lvl)
cam=camera(col,'回眸 · 85mm')
# 细纹天幕接住漫反射，与人物间隔 1.25 米
paper=Batch('无缝天幕',mat('冷灰绢',rough=.957,spec=.1,dye=True),lambda *p:p,None,col)
def wall(u,t):
 x=-4.5+9*u;z=lvl-1.62+t*3.24;val=g((x-.33)/.79,(z-1.42)/.74)
 c=V(hexv(0x13212b)).lerp(V(hexv(0x406064)),val)*(.91+.046*cos(35*x+9*z)+.04*sin(x*19+z*13))
 return (x,1.42,z),None,c
paper.grid(wall,122,79);wb=paper.done();wb.visible_shadow=False
area(col,'后侧漫反射',(-1.33,-.09,lvl+.13),(0,0,lvl),1.14,9.,0xffceaf)
area(col,'天幕背景',(.19,.79,lvl+.55),(.3,1.4,lvl),.76,19.,0xbde6ff)
S.view_settings.exposure=.05
for f,t in [(1,'理花'),(31,'听见船声'),(53,'抬眸'),(90,'正侧'),(123,'微笑'),(146,'递花')]:S.timeline_markers.new(t,frame=f)
def ease(a,b,t):return sm(a,b,t)
def bump(a,b,c,d,t):return sm(a,b,t)*sm(d,c,t)
def blink(t,c):return bump(c-.087,c-.012,c+.032,c+.144,t)
def actframe(fr):
 t=(fr-1)/24.;x=t/7.
 lift=sm(.52,2.24,t);hush=sm(3.32,4.3,t)*sm(5.24,4.36,t)
 give=sm(5.13,6.41,t)
 yaw=-11.8+31.*sm(1.034,2.21,t)+14.2*sm(2.06,3.55,t)-38.*sm(3.97,5.37,t)
 turn=10.*sm(1.57,3.03,t)-15.*sm(4.02,5.59,t)
 pitch=12.6-16.3*sm(1.03,2.22,t)+3.8*hush+2.4*sm(4.64,5.61,t)+.67*sin(3.28*t)
 ix=-.34+.846*sm(.901,1.14,t)-.174*sm(1.59,2.25,t)-.91*sm(3.95,4.143,t)+.724*sm(4.642,5.391,t)
 iy=-.91+1.33*sm(1.,1.38,t)-.26*sm(2.12,2.82,t)-.39*hush+.02*give
 bk=blink(t,1.049)+blink(t,4.121)+blink(t,5.833)+.218*sm(1.31,.97,t)
 smile=.094+.12*lift+.377*sm(2.283,3.311,t)+.269*sm(4.52,5.89,t)+.07*sin(3.95*t)
 gesture=((1.-lift)*.83*(1.-give),(.17+.804*lift)*(1.-give),give*.921)
 pose(act,t,(yaw,pitch,1.77*sin(t*1.7)+1.37+1.94*give),(ix,iy),bk,smile,sm(.59,1.75,t)*sm(3.02,1.769,t)*.68,.073+.144*sm(1.12,1.45,t)*sm(2.54,1.67,t),turn,1.694*give-.8,1.16*sin(t*1.066),gesture,(.574+.237*sin(1.26*t),0.,0.),.118*sin(2.3*t)-.17,.046*sin(2.9*t),.64*sin(t*3.2),fr)
 focus=eyeall(act,-1)
 orbit=radians(-40.*sm(1.74,3.78,t)+39.1*sm(3.92,5.72,t)+8.*cos(t*.68))
 R=1.815-.454*sm(.06,2.65,t)+.354*give
 eye=(R*sin(orbit),-R*cos(orbit),lvl+.063-.106*x)
 target=V((.027+.012*lift-.061*give,-.042,lvl-.059+.062*lift-.113*give))
 if t>5.8:
  k=sm(5.98,6.68,t);a=act.gown.arms[-1]
  hand=act.root.matrix_basis@act.rig.matrix_basis@a.wrist.matrix_basis@V((-.077,.008,.082))
  focus=mix(focus,hand,k*.86)
 setcam(cam,eye,target,75.-20.*give,focus,6.4+1.23*give)
 camkey(cam,fr)
for fr in range(1,S.frame_end+1):actframe(fr)
inspect(S,'perform',[1,31,53,88,104,124,165])
