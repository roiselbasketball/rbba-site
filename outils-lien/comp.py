import numpy as np
from PIL import Image,ImageFilter
im=Image.open('reunion.jpg').convert('RGB')
a=np.asarray(Image.open('m-isnet.png'),'f4')/255;b=np.asarray(Image.open('m-human.png'),'f4')/255
H,W=a.shape
m=a.copy();
# joueur assis : le second modèle le voit mieux
m=np.clip((m-.35)/.5,0,1)
y0,y1,x0,x1=800,1400,900,1190;q=a[y0:y1,x0:x1];m[y0:y1,x0:x1]=np.clip((q-.10)/.30,0,1)
hs=np.asarray(im.convert('HSV'),'i4');rg=((hs[...,0]<8)|(hs[...,0]>245))&(hs[...,1]>150)
z=np.zeros_like(m);yy,xx=np.mgrid[0:H,0:W]
m=np.where((z>0)&((a<.93)|rg),0,m)
m[1330:]=0
b3=a[1130:,1560:1960];m[1130:,1560:1960]=np.clip((b3-.78)/.18,0,1)
rgb=np.asarray(im,'f4')/255
# neutralise les couleurs étrangères au club (vert, bleu, rouge du décor) sans toucher la peau
import colorsys
mx=rgb.max(2);mn=rgb.min(2);c=mx-mn
r,g,bb=rgb[...,0],rgb[...,1],rgb[...,2]
etr=((g>r*1.15)|(bb>r*1.18))&(c>.10)
L=(rgb*[.3,.59,.11]).sum(2,keepdims=True)
k=np.asarray(Image.fromarray((etr*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.5)),'f4')[...,None]/255
rgb=rgb*(1-k)+(L*np.array([.62,.58,.52]))*k
q=rgb[655:885,1262:1450];l=q.mean(2,keepdims=True);f=np.zeros(q.shape[:2],'f4');f[12:-12,12:-12]=1;f=np.asarray(Image.fromarray((f*255).astype('u1')).filter(ImageFilter.GaussianBlur(6)),'f4')[...,None]/255;ref=np.asarray(im.crop((1262,885,1450,1115)).filter(ImageFilter.GaussianBlur(1)),'f4')/255;rgb[655:885,1262:1450]=q*(1-f)+ref*f
out=np.dstack([rgb,m]);Image.fromarray((out.clip(0,1)*255).astype('u1'),'RGBA').save('equipe.png')
def grad(W,H,c0,c1,cx,cy,r):
    y,x=np.mgrid[0:H,0:W];d=np.sqrt(((x/W-cx)*W/H)**2+((y/H-cy))**2)/r
    t=np.clip(d,0,1)[...,None]**1.3
    return np.array(c0)*(1-t)+np.array(c1)*t
def art(W,H,s,ox,oy,mode):
    e=Image.open('equipe.png');e=e.resize((int(e.width*s),int(e.height*s)),Image.LANCZOS)
    if mode=='clair':bg=grad(W,H,(232,221,196),(196,178,143),.62,.35,1.15)
    else:bg=grad(W,H,(122,88,58),(30,20,14),.62,.35,.95)
    rng=np.random.default_rng(1);bg+=rng.normal(0,2.2,(H,W,1))
    base=Image.fromarray(bg.clip(0,255).astype('u1')).convert('RGBA')
    sh=Image.new('L',(W,H),0);sh.paste(e.getchannel('A'),(int(ox)+46,int(oy)+20));sh=sh.filter(ImageFilter.GaussianBlur(48))
    base=Image.composite(Image.new('RGBA',(W,H),(58,38,20,255) if mode=='clair' else (10,6,4,255)),base,sh.point(lambda v:int(v*(.34 if mode=='clair' else .7))))
    A=np.asarray(e,'f4').copy()
    if mode=='clair':A[...,:3]=255*np.clip(((A[...,:3]/255)**.90)*[1.03,1.0,.96],0,1)
    else:
        hh=np.linspace(1.08,.62,A.shape[0])[:,None,None];A[...,:3]=np.clip(A[...,:3]*hh*[1.04,.97,.88],0,255)
    lay=Image.new('RGBA',(W,H));lay.paste(Image.fromarray(A.astype('u1'),'RGBA'),(int(ox),int(oy)))
    return Image.alpha_composite(base,lay)
if __name__=='__main__':
    for md in('clair','obscur'):
        s=1.12;art(2880,1640,s,2860-1925*s,1640-1330*s,md).convert('RGB').resize((1440,820)).save(f'a-{md}.jpg',quality=90)
