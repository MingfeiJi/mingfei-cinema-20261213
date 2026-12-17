"""日蚀线 / original stereo score. Sample-domain synthesis, no recordings or sample banks."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
from pathlib import Path
Path(".build").mkdir(exist_ok=True)
R=48000
rng=np.random.default_rng(260109)
n=R*56
mix=np.zeros((n,2))
wet=np.zeros((n,2))
tau=np.pi*2
sin,exp=np.sin,np.exp
def times(d): return np.arange(round(R*d))/R
def smooth(x):
    v=np.clip(x,0,1)
    return v*v*(3-2*v)
def pitch(note):return 440*2**((note-69)/12)
def filt(x,hz,kind='low',order=2):
    return sosfilt(butter(order,hz,kind,fs=R,output='sos'),x,axis=0)
def noise(t,band):
    x=filt(rng.standard_normal(len(t)),band,'band')
    return x/(np.std(x)+1e-7)
def put(at,sound,pan=0,send=.27):
    off=round(R*at)
    a=max(off,0)
    b=min(n,off+len(sound))
    if b<=a:return
    p=np.clip(pan,-1,1)
    field=np.asarray(sound[a-off:b-off])[:,None]*np.sqrt([1-p,1+p])
    mix[a:b]+=field
    wet[a:b]+=send*field
def bell(at,note,amp,pan=0,length=4,glass=0):
    t=times(length)
    f=pitch(note)
    out=0
    for k,mag,tail in [(1,1,1),(2.002,.30,.62),(3.004,.13,.47),(4.014,.066,.26),(5.431,.071*glass,.40),(7.93,.037*glass,.14)]:
        out+=mag*sin(tau*f*k*t+.018*sin(tau*2.5*t))*exp(-t*(4.4/length)/tail)
    out+=.035*noise(t,[420,2220])*exp(-95*t)
    put(at,amp*out*smooth(t/.009)*smooth((length-t)/.36),pan,.39+.19*glass)
def choir(at,d,notes,amp,bloom=1.0):
    # Individual bowed partials drift in and out of tune. Stagger the entries.
    t=times(d)
    env=smooth(t/(d*.31))*smooth((d-t)/(d*.39))
    for j,note in enumerate(notes):
        base=pitch(note)
        for k in (-1,1):
            f=base*(1+.0024*k)
            phi=rng.random()*tau
            x=tau*f*t+phi+.25*sin(tau*(.28+.07*j)*t+phi)+.013*sin(31*t+phi)
            y=.94*sin(x)+(.24+.14*env)*sin(2*x+.34)+.18*sin(3*x+phi)+.051*sin(4*x)+.022*sin(5*x)
            y+=bloom*env**2*(.067*sin(6*x+phi)+.048*sin(7*x)+.021*sin(9*x))
            y*=.82+.13*sin(1.77*t+phi)+.05*sin(5*t+.6)
            put(at+.028*j,amp*y*env*(.78 if j>1 else 1),k*(.11+.16*j),.41)
def bass(at,note,d,amp):
    t=times(d);x=tau*pitch(note)*t
    env=smooth(t/.36)*smooth((d-t)/1.1)
    put(at,amp*env*(sin(x)+.37*sin(2*x)+.19*sin(3*x)+.1*sin(4*x+.08*sin(x))),0,.19)
def hit(at,a):
    t=times(4)
    th=tau*(38*t+2.8*(1-exp(-12*t)))
    x=sin(th)+.32*sin(th*1.506)+.185*noise(t,[50,260])*exp(-5*t)+.13*sin(th*2)
    put(at,x*smooth(t/.019)*exp(-1.42*t)*smooth(4-t)*a,0,.26)
def passby(at,d,amp,pan,band,flare=False):
    t=times(d);a=t/d
    x=noise(t,band)+.28*noise(t,[band[0],band[1]*2])
    env=sin(np.pi*a)**3*exp(-abs(a-.55)*3.)
    if flare:x+=sin(tau*(79*t+(110*d/3)*(1-(1-a)**3)))*.31
    p=pan*(1-2*a)
    put(at,x*env*(1-a)*amp,pan,.26)
    put(at,x*env*a*amp,-pan,.26)
def pulse(at,amp=.075):
    # A pair of piezo contacts followed by a long fifth.
    for dt,key,pan,gain in [(0,74,-.18,.88),(.47,81,.24,.64),(1.61,76,.07,1.)]:
        bell(at+dt,key,amp*gain,pan,2.38 if dt>1 else 1.39,.7)
        t=times(.11)
        put(at+dt-.015,amp*.23*(noise(t,[1000,3400])+.5*sin(2910*t))*exp(-60*t)*smooth(t/.002),pan,.18)
# Track I. A relay wakes up in a sea of low frequencies.
for k in [-1,1]:
    t=times(55.7)
    env=smooth(t/2)*smooth((55.7-t)/4)
    put(0,env*(noise(t,[47,142])*.009+noise(t,[240,690])*.0024+.0016*noise(t,[1100,3600])),k*.88,.11)
bass(.12,26,7.9,.083)
choir(-1.18,8.96,[50,57,64],.021)
pulse(1.35,.096)
passby(2.27,5.8,.042,-.72,[91,370],True)
# Track II. The two fourths in the signal slowly become a melody over a pedal D.
chords=[(3.96,6.6,26,[45,50,53,64]),(7.14,6.8,22,[46,53,57,62]),(10.35,6.7,29,[45,48,55,60]),(13.63,6.5,24,[43,50,52,60]),(16.91,6.7,22,[46,50,57,65]),(20.19,5.7,21,[45,52,58,62])]
for i,(at,d,key,notes) in enumerate(chords):
    choir(at,d,notes,.023+i*.0016)
    bass(at+.49,key,d-.7,.093)
for at,k,d in [(5.54,62,3.4),(6.48,69,2),(7.35,74,2.4),(7.82,81,1.8),(8.96,76,3.1),(10.45,72,3),(11.56,69,4.4),(13.15,67,3.6),(14.35,65,1.7),(14.82,72,1.9),(15.96,67,3.1),(17.56,69,3.6),(18.94,74,2.6),(20.35,69,2.2),(20.82,76,2.4),(21.96,70,3.2)]:
    bell(at,k,.061 if k<76 else .04,rng.uniform(-.4,.4),d,.5)
hit(5.48,.14);hit(11.55,.14);hit(17.52,.175)
passby(8.2,2.9,.047,.85,[200,1700])
passby(11.1,2.1,.041,-.9,[150,800])
passby(14.26,3.65,.064,.92,[57,405],True)
passby(17.25,7.36,.066,-.72,[84,621])
passby(20.18,4.4,.051,.7,[420,2700])
hit(22.54,.185)
bass(22.63,26,4.1,.085)
bell(25.35,74,.045,-.12,1.31,.7)
bell(25.82,81,.028,.17,1.3,.7)
# Track III. The expected last note vanishes. A very distant call in the dark.
pulse(28.85,.027)
passby(30.6,7.5,.076,-.78,[59,440],True)
passby(32.79,3.8,.029,.48,[800,4800])
choir(30.14,7.46,[50,57,64],.026,.21)
bass(31.45,26,6.1,.101)
# A new sonority. Same three pitches, major harmony, flashes panning across the ice.
for i,(k,notes) in enumerate([(31,[47,50,57,62,69]),(26,[45,50,54,61,69]),(23,[47,54,57,62,66]),(28,[47,52,55,62,67]),(26,[45,50,54,64,69])]):
    t=32.72+3.2*i
    choir(t,6.94 if i<4 else 7.5,notes,.033 if i<3 else .021)
    bass(t+.67,k,6.12,.124 if i<3 else .075)
for at,note,d in [(33.35,74,3),(33.82,81,2.9),(34.96,76,4),(36.22,74,2.67),(37.37,71,2.6),(38.2,69,2.3),(39.31,66,2.4),(40.13,62,4.2),(41.35,74,2.8),(41.82,81,1.9),(42.96,76,4.6),(44.14,78,3.8),(45.12,79,3),(46.15,74,4.1),(47.19,69,3.4),(48.41,67,3)]:
    bell(at,note,.079 if note<76 else .052,rng.uniform(-.4,.4),d,.63)
    if note in (74,76,62):bell(at+.009,note-12,.05,.21,d+.8)
for i in range(49):
    t=33.78+i*.118+rng.uniform(-.033,.033)
    k=rng.choice([74,78,81,83,86,88,90,93])
    bell(t,k,.024*(.41+.59*sin(i*.119)**2),np.sin(.22*i)*.85,1.34,.9)
# Three groups of crystalline overtones. Each follows a different row of shards.
for j,base in enumerate((33.38,33.85,34.99)):
    for i,partial in enumerate((1,1.506,2.031,2.708,3.112)):
        x=times(1.17)
        g=sin(tau*x*pitch([86,93,88][j])*partial)*exp(-x*(5.1+i))*smooth(x/.006)
        put(base+i*.084,g*.017/(1+.38*i),.88-.43*i,.73)
for a,vol in [(33.6,.148),(34.94,.226),(40.06,.125),(46.06,.158)]: hit(a,vol)
passby(36.83,4.1,.054,-.94,[120,720],True)
passby(43.64,4.45,.047,.7,[80,510])
pulse(49.35,.061)
bell(50.96,62,.048,-.13,4.8,.12)
# Close contact sounds live inside the aluminium shell. The same two resonances
# carry from the iris motor through the first two signals until the circuit opens.
def click(t0,amp,pan,fall=False):
    x=times(.37)
    modes=[(339,.37,.093),(661,.18,.049),(1374,.19,.037),(2801,.09,.021),(5229,.042,.015)]
    plate=sum(g*sin(tau*f*x*(.83 if fall else 1.))*exp(-x/d) for f,g,d in modes)
    plate+=.32*noise(x,[530,4700])*exp(-x*198)
    put(t0,amp*plate*smooth(x/.0013),pan,.12)
def servo(t0,duration,amp,pan,down=False):
    t=times(duration)
    u=t/duration
    rev=smooth(u/.28)*smooth((1.-u)/.24)
    if down: rev=rev[::-1]
    phase=np.cumsum(129+rev*79+1.3*sin(49*t))/R
    whirr=sin(tau*phase)+.43*sin(2*tau*phase+.1)+.2*sin(5*tau*phase)
    teeth=.46*noise(t,[490,1960])*(.69+.31*sin(phase*tau*7))
    put(t0,(teeth+.56*whirr)*rev*amp,pan,.14)
    click(t0+.026,amp*1.3,pan)
    click(t0+duration-.033,amp*1.86,pan,down)
for onset,amount,pan in [(1.35,.068,-.22),(1.82,.035,.21),(2.96,.048,.04),
                          (25.35,.058,-.13),(25.82,.042,.16),(26.37,.063,.02)]:
    click(onset-.019,amount,pan,onset>26)
servo(.55,.759,.018,-.15)
servo(25.866,.632,.02,.27,True)
# Reflected sounds: small bent modes under the ice and a high, very quiet spray.
def overtone(at,key,gain,pan,dur,shift=1.):
    t=times(dur)
    f=pitch(key)
    e=smooth(t/.042)*smooth((dur-t)*3.)*exp(-3.1*t/dur)
    for i,ratio in enumerate([1.,2.003,2.756,4.115,5.27]):
        ph=tau*f*ratio*(t+.012*shift*(1.-exp(-4.*t)))
        x=sin(ph+.004*sin(t*30))*exp(-.44*i*t)
        put(at+.006*i,gain*e*x/(i+1.1),pan*(1-.09*i),.61)
for at,key,gain,p in [(15.63,79,.016,.78),(15.97,86,.009,.36),(16.43,74,.012,-.28),
                      (33.314,86,.021,.81),(33.792,93,.015,.49),(34.935,88,.024,-.18),
                      (35.163,81,.015,-.4),(35.685,86,.011,-.77),(36.03,78,.009,-.85)]:
    overtone(at,key,gain,p,1.57,.53)
passby(15.42,1.64,.019,.92,[485,2350])
passby(45.82,2.45,.036,-.77,[79,285],True)
# The large distant chord is sustained by a thinner, bowed voice.
def bowed(at,key,dur,gain,pan):
    t=times(dur)
    drift=.0012*sin(t*30.6+.4*sin(3*t))+.0017*sin(1.9*t)
    phase=np.cumsum(tau*pitch(key)*(1.+drift-.009*exp(-9*t))/R)
    env=smooth(t/(dur*.32))*smooth((dur-t)/(dur*.43))
    body=sin(phase)+.43*sin(phase*2+.17)+.19*sin(phase*3+.063)+.101*sin(phase*4+.29)
    body+=.043*env*(sin(phase*7)+sin(phase*9))
    put(at,body*env*gain,pan,.54)
for at,key,dur,gain,pan in [(2.86,57,6.7,.017,.45),(8.78,60,5.4,.015,-.48),
                           (13.65,62,6.7,.016,.38),(18.37,57,6.4,.017,-.37),
                           (31.27,64,5.9,.022,.41),(34.16,62,6.1,.019,-.43),
                           (37.64,61,4.2,.017,.37),(40.36,64,5.71,.017,.49),
                           (44.02,59,5.31,.016,-.57),(47.12,57,6.05,.014,.29)]:
    bowed(at,key,dur,gain,pan)
# The last long answer is separated from the subject by a short reflection.
overtone(51.034,76,.013,-.47,3.3,.15)
# Shaped stereo impulse responses with early reflections, then level automation.
for i in range(2):
    t=times(4.68)
    ir=(noise(t,[170,3600])*exp(-2.1*t)+.5*noise(t,[270,9000])*exp(-3.8*t))*smooth((t-.034)/.062)
    ir*=.49/np.linalg.norm(ir)
    for sec,g in [(.031,.17),(.071,.118),(.133,-.10),(.212,.096),(.37,.07)]:
        ir[round((sec+rng.uniform(-.005,.005))*R)]+=g
    mix[:,i]+=fftconvolve(.77*wet[:,i]+.23*wet[:,1-i],ir)[:n]
t=times(56)
mix=filt(mix,26,'high')
mix*=(smooth(t/.77)*smooth((55.91-t)/3.81)*(1-.989*smooth((t-25.71)/1.16)*smooth((29.12-t)/.48)))[:,None]
mix=np.tanh(mix*1.64)
mix*=.846/np.max(abs(mix))
print('score peak %.2f dB, RMS %.2f dB'%(20*np.log10(np.max(abs(mix))),10*np.log10(np.mean(mix*mix))))
temp=Path('.build/score.new.wav')
write(temp,R,np.rint(mix*32767).astype(np.int16))
temp.replace('.build/score.wav')
