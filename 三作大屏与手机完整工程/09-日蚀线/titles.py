from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
im = Image.new("L",(1536,512),0)
d = ImageDraw.Draw(im)
font = ImageFont.truetype('Songti.ttc',205,0)
for i,c in enumerate("日蚀线"):
    a,b,e,f=d.textbbox((0,0),c,font=font)
    d.text((768+(i-1)*359-(a+e)/2,226-(b+f)/2),c,243,font=font)
d.line((329,426,713,426),157,2)
d.line((824,426,1207,426),157,2)
d.ellipse((741,399,795,453),outline=210,width=3)
d.ellipse((751,395,795,439),fill=168)
Path(".build/title.raw").write_bytes(im.tobytes())
