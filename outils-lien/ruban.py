"""La bande du maillot RBBA en tissu satiné, rendue par Blender. Repère : pixels de l'image (y vers le bas)."""
import bpy,numpy as np,math,sys
from PIL import Image
IV=(0.80,0.70,0.50);OR=(0.50,0.315,0.075);NO=(0.022,0.016,0.012)
def tex():
    w,h=512,512;a=np.zeros((h,w,3),'f4');x=np.linspace(0,1,w)
    for c,x0,x1 in[(IV,0,.045),(OR,.045,.235),(IV,.235,.30),(NO,.30,.70),(IV,.70,.765),(OR,.765,.955),(IV,.955,1)]:
        a[:,(x>=x0)&(x<=x1)]=c
    s=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
    Image.fromarray((s*255).astype('u1')).save('t-bande.png')
    # maille : petits chevrons du jersey + piqûres au bord
    yy,xx=np.mgrid[0:h,0:w];b=.5+.25*np.sin(xx*2*np.pi/8+np.abs((yy%16)-8)*.8)+.2*np.sin(yy*2*np.pi/8)
    for e in(18,w-18,118,w-118):
        on=(yy%32)<22;b=np.where((np.abs(xx-e)<3)&on,1.0,np.where(np.abs(xx-e)<6,.15,b))
    Image.fromarray((b.clip(0,1)*255).astype('u1')).save('t-maille.png')
def spl(P,n):
    P=np.array(P,float);k=len(P);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1)**.5+1e-3)]
    # Catmull-Rom centripète
    t=np.linspace(0,d[-1],n);o=np.zeros((n,P.shape[1]))
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);D=np.r_[d[0]-(d[1]-d[0]),d,d[-1]+(d[-1]-d[-2])]
    for i in range(k-1):
        m=(t>=d[i])&(t<=d[i+1]);u=t[m][:,None];t0,t1,t2,t3=D[i:i+4];p0,p1,p2,p3=Q[i:i+4]
        A1=(t1-u)/(t1-t0)*p0+(u-t0)/(t1-t0)*p1;A2=(t2-u)/(t2-t1)*p1+(u-t1)/(t2-t1)*p2;A3=(t3-u)/(t3-t2)*p2+(u-t2)/(t3-t2)*p3
        B1=(t2-u)/(t2-t0)*A1+(u-t0)/(t2-t0)*A2;B2=(t3-u)/(t3-t1)*A2+(u-t1)/(t3-t1)*A3
        o[m]=(t2-u)/(t2-t1)*B1+(u-t1)/(t2-t1)*B2
    return o
def scene(W,H,spp=64,sun=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=5
    S.render.resolution_x=W;S.render.resolution_y=H;S.render.film_transparent=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
    S.view_settings.view_transform='Standard'
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(W,H)/100;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=(W/200,-H/200,40);S.camera=o;c.clip_end=200
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.87,1);w.node_tree.nodes['Background'].inputs[1].default_value=.30
    def area(x,y,z,sz,e,col,tx,ty):
        l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=e;l.color=col;ob=bpy.data.objects.new('l',l);S.collection.objects.link(ob);ob.location=(x,y,z)
        import mathutils;ob.rotation_euler=(mathutils.Vector((tx,ty,0))-ob.location).to_track_quat('-Z','Y').to_euler()
    k=(W*W+H*H)/1e4
    area(W/100*.25,H/100*.45,W/100*.45,W/100*.25,k*6.2*sun,(1,.95,.86),W/200,-H/200)
    area(W/100*1.1,-H/100*.3,W/100*.22,W/100*.10,k*2.2*sun,(1,.86,.66),W/200,-H/200)
    return S
def mat(rep,name='bande',img='t-bande.png',maille='t-maille.png',bump=.10,rough=.5):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    uv=n.new('ShaderNodeTexCoord');im=n.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f'/home/claude/refonte/{img}');im.extension='EXTEND' if img!='t-bande.png' else 'REPEAT'
    l.new(uv.outputs['UV'],im.inputs[0])
    mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,rep,1);l.new(uv.outputs['UV'],mp.inputs[0])
    mi=n.new('ShaderNodeTexImage');mi.image=bpy.data.images.load(f'/home/claude/refonte/{maille}');mi.image.colorspace_settings.name='Non-Color';l.new(mp.outputs[0],mi.inputs[0])
    bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump*3;bu.inputs['Distance'].default_value=.05;l.new(mi.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
    l.new(im.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
    for k,v in(('Sheen Weight',.08),('Sheen Roughness',.35),('Specular IOR Level',.30),('Anisotropic',.4)):
        if k in b.inputs:b.inputs[k].default_value=v
    return m
def ruban(S,pts,n=900,seed=3,plis=1.0):
    """pts : (x, y, z, largeur, roulis en degrés)"""
    q=spl(pts,n);rng=np.random.default_rng(seed)
    C=np.c_[q[:,0]/100,-q[:,1]/100,q[:,2]/100];w=q[:,3]/100;r=np.radians(q[:,4])
    T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    Z=np.array([0,0,1.]);N=np.cross(Z,T);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;B=np.cross(T,N)
    D=N*np.cos(r)[:,None]+B*np.sin(r)[:,None];U=np.cross(T,D)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    m=17;u=np.linspace(-.5,.5,m);V=[];UV=[]
    ph=rng.uniform(0,6.28,5);fr=np.array([.55,.9,1.5,2.3,3.1])
    for j in range(m):
        s=L/np.maximum(w.mean(),.01)
        pl=sum(np.sin(s*f+p+u[j]*(2+i*1.7))*a for i,(f,p,a) in enumerate(zip(fr,ph,(.05,.035,.022,.012,.008))))
        bo=.07*(1-(2*u[j])**2)  # léger bombé du tissu
        V.append(C-D*(u[j]*w)[:,None]+U*((pl*plis+bo)*w)[:,None]);UV.append(np.c_[np.full(n,u[j]+.5),L/w.mean()])
    V=np.stack(V,1).reshape(-1,3);UV=np.stack(UV,1).reshape(-1,2)
    F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]
    me=bpy.data.meshes.new('r');me.from_pydata(V.tolist(),[],F);me.update();ul=me.uv_layers.new()
    ids=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',ids);ul.data.foreach_set('uv',UV[ids].ravel().astype('f4'))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('r',me);S.collection.objects.link(o)
    so=o.modifiers.new('s','SOLIDIFY');so.thickness=.03;me.materials.append(mat(2.0));return o
def rendre(S,p):
    S.render.filepath=p;bpy.ops.render.render(write_still=True)
tex()
