"""Series end card: ALTRAD logo + sign-off line. 1920x1080, 24 fps, 5 s. Rendered with Pillow, encoded with ffmpeg."""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1920,1080,24,5.0
root=os.path.dirname(os.path.abspath(__file__))
logo=Image.open(os.path.join(root,'../../素材库/品牌/altrad_logo.png')).convert('RGBA')
font=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',64)
RED=(226,0,26); INK=(40,40,44)
words=["Think Safe.","Build Safe.","Go Home Safe."]
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(root,'endcard_5s.mp4')
tmp=tempfile.mkdtemp()
# background: white with a soft grey radial falloff
bg=Image.new('RGB',(W,H),'white'); g=Image.radial_gradient('L').resize((W*2,H*2)).crop((W//2,H//2,W*3//2,H*3//2))
bg=Image.composite(Image.new('RGB',(W,H),(236,237,240)),bg,g.point(lambda v:int(v*0.55)))
LS=440; ly=170
for i in range(int(DUR*FPS)):
    t=i/FPS; fr=bg.copy(); d=ImageDraw.Draw(fr)
    a=ease(t/0.7); s=0.86+0.14*a
    L=logo.resize((int(LS*s),int(LS*s)),Image.LANCZOS)
    alpha=L.getchannel('A').point(lambda v:int(v*a)); L.putalpha(alpha)
    fr.paste(L,((W-L.width)//2,ly+(LS-L.height)//2),L)
    # red rule wipes out from the centre
    r=ease((t-0.6)/0.5)
    if r>0: hw=int(260*r); d.rectangle([W//2-hw,ly+LS+48,W//2+hw,ly+LS+54],fill=RED)
    # sign-off, word groups rise in
    full=' '.join(words); tw=d.textlength(full,font=font); x=(W-tw)/2; y=ly+LS+90
    for k,wd in enumerate(words):
        p=ease((t-1.1-0.35*k)/0.5)
        if p>0:
            layer=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(layer).text((x,y+int(24*(1-p))),wd,font=font,fill=(RED if k==2 else INK)+(int(255*p),))
            fr.paste(layer,(0,0),layer)
        x+=d.textlength(wd+' ',font=font)
    fr.save(f'{tmp}/{i:04d}.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{tmp}/%04d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','16',out],check=True)
print(out)
