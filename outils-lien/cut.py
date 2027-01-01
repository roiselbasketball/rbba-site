import numpy as np,onnxruntime as o
from PIL import Image
im=Image.open('reunion.jpg').convert('RGB');W,H=im.size
for name in('isnet','human'):
    s=o.InferenceSession(f'/home/claude/detour/{name}.onnx');i=s.get_inputs()[0];print(name,i.shape,i.name)
    n=i.shape[2] if isinstance(i.shape[2],int) else 1024
    acc=np.zeros((H,W),'f4');cnt=np.zeros((H,W),'f4')
    for (x0,y0,x1,y1) in [(150,330,2000,1568),(150,330,1100,1330),(900,330,1950,1330)]:
        c=im.crop((x0,y0,x1,y1));a=np.asarray(c.resize((n,n),Image.LANCZOS),'f4')/255
        a=(a-.5)/1.0 if name=='isnet' else (a-np.array([.485,.456,.406]))/np.array([.229,.224,.225])
        r=s.run(None,{i.name:a.transpose(2,0,1)[None].astype('f4')})[0].squeeze()
        r=(r-r.min())/(r.max()-r.min()+1e-6)
        m=np.asarray(Image.fromarray(r.astype('f4')).resize((x1-x0,y1-y0),Image.BICUBIC))
        acc[y0:y1,x0:x1]=np.maximum(acc[y0:y1,x0:x1],m)
    Image.fromarray((acc.clip(0,1)*255).astype('u1')).save(f'm-{name}.png')
