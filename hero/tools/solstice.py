# Builds Solstice for the Worldfall cutscene: two poses of one sculpted body. Run: python3 solstice.py out.glb
# Vertex colour: R = how far along the arm (0 shoulder, 1 fingertips), G = how far down the leg, B = shade baked from the shape.
import bpy,sys,math
import numpy as np
from mathutils import Vector as V,kdtree
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
def body(name,arms,legs,lean):
    mb=bpy.data.metaballs.new(name);mb.resolution=.016;mb.threshold=.6;ob=bpy.data.objects.new(name,mb);bpy.context.collection.objects.link(ob);paths=[]
    def e(p,r,s=(1,1,1)):
        b=mb.elements.new();b.type='ELLIPSOID';b.co=p;b.radius=r*1.72;b.size_x,b.size_y,b.size_z=s;b.stiffness=2.4;m=max(s);return b
    def limb(a,b,ra,rb,n=9,bulge=0,at=.35):
        a,b=V(a),V(b)
        for i in range(n):
            t=i/(n-1);r=ra+(rb-ra)*t+bulge*math.exp(-((t-at)/.22)**2);x=mb.elements.new();x.type='BALL';x.co=a.lerp(b,t);x.radius=r*1.72;x.stiffness=2.4
    # trunk: x across, y front(-)/back(+), z up; origin at the waist
    e((0,.01,.02),.15,(1.0,.72,.62));e((0,0,-.1),.165,(1.02,.8,.62));e((0,.0,.16),.15,(1.0,.72,.8));e((0,0,.32),.185,(1.08,.74,.72))
    for s in(-1,1):
        e((s*.085,-.075,.375),.1,(1.05,.55,.72));e((s*.12,.055,.3),.115,(.72,.6,1.15));e((s*.105,.03,.49),.075,(1.1,.8,.55));e((s*.07,.075,-.14),.1,(.9,.85,.95))
        for k,z in enumerate((.06,.13,.2)):e((s*.038,-.092,z),.042,(1,.5,.72))
    limb((0,.015,.5),(0,-.005,.64),.062,.056,5)
    e((0,-.005,.765),.098,(.86,1.04,1.18));e((0,-.045,.7),.062,(.86,.9,.8));e((0,.03,.8),.088,(.9,1,.95))
    for s,(el,wr,hd) in zip((-1,1),arms):
        sh=V((s*.2,.01,.455));el,wr,hd=V(el),V(wr),V(hd);e(sh,.092,(1,1,1));limb(sh,el,.062,.047,9,.014,.45);limb(el,wr,.05,.032,9,.012,.25);d=(hd-wr).normalized();side=V((s,0,0));side=(side-d*side.dot(d)).normalized();paths.append(('arm',[sh,el,wr,hd+d*.1]))
        nrm=d.cross(side).normalized();palm=wr+d*.055
        for q in(-1,0,1):limb(palm-d*.03+side*q*.022,palm+d*.028+side*q*.024,.02,.019,4)
        for q in range(4):
            base=palm+d*.035+side*(q-1.5)*.0205;ln=(.062,.076,.072,.055)[q if s>0 else 3-q];tip=base+d*ln*.75+side*(q-1.5)*.007;limb(base,tip,.0105,.0095,6);limb(tip,tip+d*ln*.3+nrm*.012*s,.0092,.008,4)
        limb(palm-d*.01+side*-.034*1,palm+d*.045+side*-.066,.0125,.0095,6)
    for s,(kn,an,to) in zip((-1,1),legs):
        hp=V((s*.093,0,-.17));kn,an,to=V(kn),V(an),V(to);limb(hp,kn,.092,.056,11,.012,.3);limb(kn,an,.056,.036,11,.018,.28);limb(kn+V((0,.018,-.06)),kn.lerp(an,.45)+V((0,.03,0)),.036,.036,4);limb(an,to,.036,.03,6,.006,.6);e(an+(an-kn).normalized()*.02,.036);paths.append(('leg',[hp,kn,an,to]))
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(ob)
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.0075;m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=3;m=o.modifiers.new('d','DECIMATE');m.ratio=.3
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());rs=np.random.RandomState(1);dirs=rs.normal(size=(40,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    def along(p,pts):
        L=[(pts[i+1]-pts[i]).length for i in range(len(pts)-1)];tot=sum(L);best=(9,0);acc=0
        for i,l in enumerate(L):
            d=pts[i+1]-pts[i];t=max(0,min(1,(p-pts[i]).dot(d)/(l*l)));q=(p-pts[i]-d*t).length
            if q<best[0]:best=(q,(acc+t*l)/tot)
            acc+=l
        return best
    col=me.color_attributes.new('Color','FLOAT_COLOR','POINT')
    for v in me.vertices:
        A=min((along(v.co,p) for k,p in paths if k=='arm'),key=lambda x:x[0]);G=min((along(v.co,p) for k,p in paths if k=='leg'),key=lambda x:x[0]);n=v.normal;hit=0;c=0
        for d in dirs:
            d=V(d)
            if d.dot(n)<.05:continue
            c+=1
            if bv.ray_cast(v.co+n*.004,d,.22)[0]:hit+=1
        col.data[v.index].color=(A[1] if A[0]<.11 and A[1]>.02 else 0,G[1] if G[0]<.16 and v.co.z<-.1 else 0,1-hit/max(1,c)*.85,1)
    me.color_attributes.active_color=col;print(name,len(me.vertices),len(me.polygons));return o
rs=[]
rs.append(body('push',(((-.33,-.03,.7),(-.24,-.1,.96),(-.235,-.12,1.06)),((.31,-.05,.72),(.2,-.12,.97),(.195,-.14,1.07))),(((-.12,-.1,-.6),(-.12,.1,-1.02),(-.12,.02,-1.17)),((.13,-.03,-.63),(.14,.09,-1.08),(.145,.03,-1.24))),0))
rs.append(body('calm',(((-.34,.05,.17),(-.41,-.03,-.09),(-.425,-.055,-.17)),((.34,.05,.17),(.41,-.03,-.09),(.425,-.055,-.17))),(((-.11,-.05,-.62),(-.12,.04,-1.07),(-.12,-.02,-1.22)),((.12,-.11,-.6),(.125,.08,-1.02),(.125,0,-1.17))),0))
for o in rs:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=sys.argv[1],export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_materials='NONE',export_texcoords=False)
