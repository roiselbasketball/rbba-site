from ruban import *
from PIL import ImageDraw,ImageFont,ImageFilter
import sys,bmesh
q='vite' in sys.argv;R='/home/claude/refonte/'
def srgb(c):return tuple(int(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in c)
def maillot(num,nom,seed):
    W,H=1400,940;K=2
    im=Image.new('RGB',(W*K,H*K),srgb((.74,.645,.455)));d=ImageDraw.Draw(im);b=Image.new('L',im.size,90)
    # la bande du maillot court sur le bord droit
    bx=1180*K;bw=150*K;t=Image.open('t-bande.png').resize((bw,H*K));im.paste(t,(bx,0))
    db=ImageDraw.Draw(b)
    for e in(bx,bx+bw):db.line([(e,0),(e,H*K)],fill=20,width=6)
    F=ImageFont.truetype('graduate.ttf',640*K);f2=ImageFont.truetype('graduate.ttf',118*K)
    def cousu(txt,f,cx,cy,ep):
        m=Image.new('L',im.size);ImageDraw.Draw(m).text((cx,cy),txt,font=f,fill=255,anchor='mm',stroke_width=ep[2]*K,stroke_fill=255)
        l=[]
        for e in ep:
            n=Image.new('L',im.size);ImageDraw.Draw(n).text((cx,cy),txt,font=f,fill=255,anchor='mm',stroke_width=e*K,stroke_fill=255);l.append(n)
        im.paste(Image.new('RGB',im.size,srgb(OR)),mask=l[2]);im.paste(Image.new('RGB',im.size,srgb((.78,.69,.5))),mask=l[1]);im.paste(Image.new('RGB',im.size,srgb(NO)),mask=l[0])
        rel=sum(np.asarray(x,'f4')/255*h for x,h in zip(l,(45,45,70)))
        a=np.asarray(b,'f4')+np.asarray(Image.fromarray(rel.clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(2)),'f4')*.9
        b.paste(Image.fromarray(a.clip(0,255).astype('u1')))
    cousu(nom,f2,590*K,150*K,(5,9,13));cousu(num.replace('0','O'),F,590*K,560*K,(12,22,34))
    # maille du jersey
    yy,xx=np.mgrid[0:H*K,0:W*K];g=np.asarray(b,'f4')+9*np.sin(xx*2*np.pi/9)*np.sin(yy*2*np.pi/9+np.pi*(xx//9%2))
    im.save('t-m.png');Image.fromarray(g.clip(0,255).astype('u1')).save('t-mb.png')
    S=scene(W,H,20 if q else 110,sun=.36);S.render.film_transparent=False;S.render.resolution_percentage=50 if q else 100
    nx,ny=280,190;V=[];UV=[]
    for j in range(ny):
        for i in range(nx):
            u,v=i/(nx-1),j/(ny-1);x,y=u*W/100,-v*H/100
            z=.34*math.sin(x*.62+y*.33+seed)+.20*math.sin(x*1.25-y*.55+seed*2)+.11*math.sin(x*.5+y*1.35+1.2)+.06*math.sin(x*2.6+y*1.1+seed)
            z+=.30*math.exp(-(((x*.55 if seed<2 else -x*.42+4.6)+y+4.4+seed*.3)**2)/.16)*(.4+.6*u)+.22*math.exp(-((x*.9+y+.8)**2)/.10)*(1-u)
            V.append((x*1.06-.4,y*1.06+.28,z));UV.append((u,1-v))
    F=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(ny-1) for i in range(nx-1)]
    me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);me.update();ul=me.uv_layers.new()
    for lo in me.loops:ul.data[lo.index].uv=UV[lo.vertex_index]
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('m',me);S.collection.objects.link(o)
    me.materials.append(mat(1,'m','t-m.png','t-mb.png',bump=.22,rough=.55))
    rendre(S,R+f'maillot-{num}.png')
def metal(c,r):
    m=bpy.data.materials.new('met');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=r;return m
def sifflet():
    W,H=1500,1100;S=scene(W,H,24 if q else 140,sun=.62);S.render.resolution_percentage=50 if q else 100
    w=S.world.node_tree.nodes['Background'];w.inputs[1].default_value=.5
    nt=S.world.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');wv=nt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=.55;wv.inputs['Distortion'].default_value=1.5;wv.bands_direction='DIAGONAL'
    rp=nt.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.10,.07,.04,1);rp.color_ramp.elements[1].color=(1.9,1.75,1.5,1);rp.color_ramp.elements[0].position=.25;rp.color_ramp.elements[1].position=.8
    nt.links.new(tc.outputs['Generated'],wv.inputs[0]);nt.links.new(wv.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],w.inputs[0])
    # corps : profil d'un sifflet à bille, extrudé
    import mathutils;r=1.75;cx,cy=0,0;pr=[]
    for k in range(0,49):
        an=math.radians(62-(k/48)*(-0+332-18)*-1) # tour complet en laissant la fenêtre
        pr.append((cx+r*math.cos(an),cy+r*math.sin(an)))
    pr=[(r*math.cos(math.radians(a)),r*math.sin(math.radians(a))) for a in np.linspace(68,352,70)]
    pr+=[(5.1,.10),(5.1,.98),(2.05,r*.985),(1.35,.62)]
    cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=.62;cu.bevel_depth=.10;cu.bevel_resolution=5
    sp=cu.splines.new('POLY');sp.points.add(len(pr)-1)
    for p,(x,y) in zip(sp.points,pr):p.co=(x,y,0,1)
    sp.use_cyclic_u=True;ob=bpy.data.objects.new('s',cu);S.collection.objects.link(ob);cu.materials.append(metal((.74,.50,.17),.16))
    # blason gravé sur la face
    im=Image.open('blason-ivoire.png');al=im.getchannel('A').resize((700,int(700*im.height/im.width)),Image.LANCZOS);Image.merge('RGBA',[Image.new('L',al.size,v) for v in(34,24,12)]+[al]).save('t-bl.png')
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.02,.735));pl=bpy.context.object;pl.scale=(2.0,2.0*al.height/al.width,1)
    m=bpy.data.materials.new('b');m.use_nodes=True;n=m.node_tree.nodes;ti=n.new('ShaderNodeTexImage');ti.image=bpy.data.images.load(R+'t-bl.png');b=n['Principled BSDF'];m.node_tree.links.new(ti.outputs[0],b.inputs['Base Color']);m.node_tree.links.new(ti.outputs[1],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.5;pl.data.materials.append(m)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.5,minor_radius=.055,location=(0,0,.72),major_segments=96,minor_segments=14);ce=bpy.context.object;ce.data.materials.append(metal((.74,.50,.17),.12))
    for f in ce.data.polygons:f.use_smooth=True
    bpy.ops.mesh.primitive_torus_add(major_radius=.52,minor_radius=.085,location=(-2.02,.95,0),rotation=(math.radians(28),math.radians(35),0),major_segments=64,minor_segments=20);an=bpy.context.object;an.data.materials.append(metal((.72,.47,.14),.2))
    for f in an.data.polygons:f.use_smooth=True
    e=bpy.data.objects.new('g',None);S.collection.objects.link(e)
    for o in(ob,pl,an,ce):o.parent=e
    e.location=(7.0,-7.6,1.6);e.rotation_euler=(math.radians(-14),math.radians(20),math.radians(-16));e.scale=(1.25,)*3
    # le cordon : la bande entre par la gauche, passe dans l'anneau, repart à droite
    A=(465,560)
    ruban(S,[(1660,300,-60,124,12),(1330,345,-60,120,6),(1010,395,-20,112,-8),(740,420,50,92,-34),(A[0]-6,A[1]+22,160,50,-100),(430,640,90,56,-140),(330,600,20,72,-170),(400,430,-40,92,-196),(640,250,-60,112,-205),(960,190,-40,120,-180),(1260,135,-40,122,-172),(1680,95,-40,124,-178)],1000,seed=5,plis=1.2)
    rendre(S,R+'sifflet.png')
def etiquette():
    W,H=1700,760;S=scene(W,H,20 if q else 120,sun=.62);S.render.resolution_percentage=50 if q else 100;K=2
    lw,lh=560*K,380*K;im=Image.new('RGB',(lw,lh),srgb((.030,.022,.016)));bl=Image.open('blason-ivoire.png');bb=bl.resize((int(250*K*bl.width/bl.height),250*K),Image.LANCZOS)
    iv=srgb((.80,.71,.52));im.paste(Image.new('RGB',bb.size,iv),((lw-bb.width)//2,26*K),bb.getchannel('A'))
    f=ImageFont.truetype('archivo.ttf',33*K);f.set_variation_by_axes([700,112]) if 0 else None
    d=ImageDraw.Draw(im);d.text((lw//2,318*K),'Cousu à Roisel, Somme',font=f,fill=iv,anchor='mm')
    for e in(12*K,lh-12*K):
        for x in range(10*K,lw-10*K,18*K):d.line([(x,e),(x+11*K,e)],fill=srgb(OR),width=3*K)
    im.save('t-et.png');yy,xx=np.mgrid[0:lh,0:lw];g=110+np.asarray(im.convert('L'),'f4')*.35+40*np.sin(yy*np.pi/3)+18*np.sin(xx*np.pi/3);Image.fromarray(g.clip(0,255).astype('u1')).save('t-etb.png')
    ruban(S,[(2000,300,0,190,175),(1640,250,20,186,190),(1360,330,40,182,172),(1130,360,30,180,184),(920,345,40,180,180),(760,350,50,180,180)],700,seed=8,plis=1.1)
    nx,ny=60,40;V=[];UV=[]
    for j in range(ny):
        for i in range(nx):
            u,v=i/(nx-1),j/(ny-1);x=(u-.5)*5.6;y=(v-.5)*-3.8;V.append((x,y,.16*math.sin(x*.9+.4)+.10*math.cos(y*1.1)+.5));UV.append((u,1-v))
    F=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(ny-1) for i in range(nx-1)]
    me=bpy.data.meshes.new('e');me.from_pydata(V,[],F);me.update();ul=me.uv_layers.new()
    for lo in me.loops:ul.data[lo.index].uv=UV[lo.vertex_index]
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('e',me);S.collection.objects.link(o);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.05
    me.materials.append(mat(1,'e','t-et.png','t-etb.png',bump=.16,rough=.6));o.location=(6.3,-3.6,.45);o.rotation_euler=(0,0,math.radians(3))
    rendre(S,R+'etiquette.png')
def ombre(n,f=.38,dx=12,dy=30,fl=20):
    r=Image.open(n+'.png').convert('RGBA');sh=Image.new('L',r.size);sh.paste(r.getchannel('A'),(dx,dy));sh=sh.filter(ImageFilter.GaussianBlur(fl)).point(lambda v:int(v*f))
    Image.alpha_composite(Image.merge('RGBA',[Image.new('L',r.size,v) for v in(46,30,16)]+[sh]),r).save(n+'-o.png')
if 'm' in sys.argv:maillot('70','RBBA',1);maillot('90','RBBA',2.4)
if 's' in sys.argv:sifflet();ombre('sifflet')
if 'e' in sys.argv:etiquette();ombre('etiquette')
