from ruban import *
import sys
from PIL import ImageFilter
q='vite' in sys.argv
V={ # W, haut visible, H totale, échelle, décalage x
 'large':(2880,1120,1560,1.24,2890-1925*1.24),
 'tel':(1170,1010,1330,1.16,-262*1.16),
}
for nom,(W,H0,H,s,ox) in V.items():
    if len([a for a in sys.argv[1:] if a!='vite']) and nom not in sys.argv:continue
    oy=H0-1215*s;x0,y0=967*s+ox,1139*s+oy
    e=Image.open('equipe.png');e=e.resize((int(e.width*s),int(e.height*s)),Image.LANCZOS)
    a=np.asarray(e,'f4').copy();a[...,:3]=255*np.clip(((a[...,:3]/255)**.92)*[1.02,1.0,.965],0,1);e=Image.fromarray(a.astype('u1'),'RGBA')
    full=Image.new('RGBA',(W,H));al=Image.new('L',(W,H));al.paste(e.getchannel('A'),(int(ox)+34,int(oy)+14));al=al.filter(ImageFilter.GaussianBlur(40)).point(lambda v:int(v*.34))
    full=Image.merge('RGBA',[Image.new('L',(W,H),v) for v in(70,48,24)]+[al]);t=Image.new('RGBA',(W,H));t.paste(e,(int(ox),int(oy)));full=Image.alpha_composite(full,t)
    fa=np.asarray(full).copy();fa[H0:,:,3]=0
    full=Image.fromarray(fa,'RGBA')
    if nom=='large':
        P=[(x0+3,y0-3,4,50,0),(x0-3,y0+50,16,54,0),(x0-50,y0+140,70,76,14),(x0-240,y0+235,140,112,35),(x0-560,y0+262,190,140,12),(x0-830,y0+205,230,152,-38),(x0-905,y0+95,290,152,-95),(x0-770,y0+35,340,154,-160),(x0-545,y0+140,310,160,-196),(x0-250,y0+300,240,172,-180),(x0+230,y0+335,220,180,-170),(x0+740,y0+255,240,184,-206),(x0+1120,y0+250,240,188,-182),(x0+1420,y0+335,240,190,-176)]
    else:
        P=[(x0+2,y0-3,4,46,0),(x0-3,y0+45,16,50,0),(x0-40,y0+120,60,66,16),(x0-190,y0+190,120,88,34),(x0-430,y0+200,160,104,8),(x0-620,y0+150,200,112,-45),(x0-655,y0+70,250,112,-98),(x0-530,y0+30,290,114,-162),(x0-350,y0+120,260,120,-196),(x0-90,y0+235,200,128,-180),(x0+190,y0+225,200,134,-200),(x0+480,y0+250,200,138,-176)]
    S=scene(W,H,20 if q else 120);S.render.resolution_percentage=40 if q else 100
    ruban(S,P,1100,plis=1.25);rendre(S,f'/home/claude/refonte/r-{nom}.png')
    r=Image.open(f'r-{nom}.png').resize((W,H),Image.LANCZOS)
    sh=Image.new('L',(W,H));sh.paste(r.getchannel('A'),(14,32));sh=sh.filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.40))
    full=Image.alpha_composite(full,Image.merge('RGBA',[Image.new('L',(W,H),v) for v in(46,30,16)]+[sh]));full=Image.alpha_composite(full,r);full.save(f'heros-{nom}.png')
    v=Image.new('RGBA',(W,H),(221,207,175,255));v.paste((244,239,228,255),(0,H0,W,H));Image.alpha_composite(v,full).convert('RGB').resize((W//2,H//2)).save(f'v-{nom}.jpg',quality=90)
