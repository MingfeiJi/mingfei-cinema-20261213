"""Minimal Standard MIDI file reader for validating the format-0 channel used by the app."""
def unpack(b):
 assert b[:4]==b'MThd' and b[14:18]==b'MTrk' and len(b)==int.from_bytes(b[18:22],'big')+22
 i=22
 def vlq():
  nonlocal i
  n=0
  while True:
   x=b[i];i+=1;n=n*128+(x&127)
   if x<128:return n
 notes=[];tick=0
 while i<len(b):
  tick+=vlq();status=b[i];i+=1
  if status==255:
   i+=1;length=vlq();i+=length
  elif status==192:i+=1
  elif status in (144,128):
   if status==144: notes.append((b[i],tick/960))
   i+=2
  else: raise AssertionError(status)
 return notes

