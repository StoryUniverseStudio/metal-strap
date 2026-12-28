"""Builds the parametric Metal strap node group: a Metal sheet, bent flat, L-shaped or U-shaped, or rolled into an eye. Imported by the other scripts."""
import bpy,math
ENDS='Square','Rounded','Pointed','Leaf','Rolled'
def build(sheet):
    g=bpy.data.node_groups.new('Metal strap','GeometryNodeTree'); g.is_modifier=True; I=g.interface
    I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    def S(p,n,t,d=None,lo=None,hi=None,sub=None,tip=''):
        s=I.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+t,parent=p); s.description=tip
        if sub: s.subtype=sub
        if d is not None: s.default_value=d
        if lo is not None: s.min_value=lo
        if hi is not None: s.max_value=hi
        return s
    p=I.new_panel('Size'); S(p,'Length','Float',.3,.02,5,'DISTANCE','The middle section, measured along the face that touches the wood'); S(p,'Width','Float',.028,.006,.4,'DISTANCE'); S(p,'Thickness','Float',.003,.0008,.03,'DISTANCE'); S(p,'Edge radius','Float',.0006,.0001,.01,'DISTANCE','How rounded the edges are')
    p=I.new_panel('Bends')
    for k in '12': S(p,f'Arm {k}','Float',0.,0,3,'DISTANCE','Length past the bend. 0 for no bend'); S(p,f'Angle {k}','Float',math.pi/2,0,math.pi*.75,'ANGLE')
    S(p,'Bend radius','Float',.0015,.0002,.2,'DISTANCE','On the inside of the bend')
    p=I.new_panel('Ends'); menus=[S(p,f'End {k}','Menu') for k in '12']; S(p,'Tip length','Float',.045,.005,.5,'DISTANCE','For pointed and leaf ends')
    p=I.new_panel('Nail holes'); S(p,'Holes in the middle','Int',0,0,100); S(p,'Holes per arm','Int',0,0,100); S(p,'Hole size','Float',.005,.001,.05,'DISTANCE','Diameter'); S(p,'Hole margin','Float',.03,.002,.5,'DISTANCE','From an end or a bend to the first hole')
    p=I.new_panel('Condition'); S(p,'Seed','Int',1,0,100000,tip='A different strap for each number')
    for n,d,tip in(('Unevenness',.5,'Slightly wavy edges and thickness, from being forged by hand'),('Hammer marks',.5,'Shallow, overlapping dents'),('Edge wear',.4,'Rubbed, softened edges'),('Pitting',.3,'Small rust pits. Hero only')): S(p,n,'Float',d,0,1,'FACTOR',tip)
    p=I.new_panel('Materials'); S(p,'Metal','Material')
    menu=S(None,'Detail','Menu',tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    # added in 1.1.0, after the others so that existing input numbers stay the same
    p=I.new_panel('Rolled end'); S(p,'Pin width','Float',.005,.001,.05,'DISTANCE','For a Rolled End 1, which curls into an eye. Length is then measured from the middle of the eye'); S(p,'Knuckles','Int',1,1,25,tip='How many loops share the pin, counting both halves of a hinge'); S(p,'Other half','Bool',False,tip='Keeps the knuckles that the first half leaves out')
    p=I.new_panel('Shape and hole rows'); S(p,'Taper','Float',0.,0,.9,'FACTOR','How much narrower it gets towards End 2'); S(p,'Hole rows','Int',1,1,20,tip='Side by side, across the strap')
    X=0
    def N(t,**k):
        nonlocal X
        n=g.nodes.new(t); X+=1; n.location=((X%40)*190,-(X//40)*320)
        for a,b in k.items(): setattr(n,a,b)
        return n
    L=g.links.new; gi=N('NodeGroupInput').outputs
    def put(v,s):
        if isinstance(v,(int,float,tuple)): s.default_value=v
        else: L(v,s)
    def m(op,*a):
        n=N('ShaderNodeMath',operation=op)
        for i,v in enumerate(a): put(v,n.inputs[i])
        return n.outputs[0]
    add=lambda *a:a[0] if len(a)==1 else m('ADD',a[0],add(*a[1:]))
    mul=lambda *a:a[0] if len(a)==1 else m('MULTIPLY',a[0],mul(*a[1:]))
    sub=lambda a,b:m('SUBTRACT',a,b); div=lambda a,b:m('DIVIDE',a,b); ab=lambda a:m('ABSOLUTE',a); mn=lambda a,b:m('MINIMUM',a,b); mx=lambda a,b:m('MAXIMUM',a,b); gt=lambda a,b:m('GREATER_THAN',a,b)
    gauss=lambda t:m('EXPONENT',mul(t,t,-1.)); cl=lambda v,a,b:mn(mx(v,a),b); sw=lambda f,a,b:add(mul(sub(1.,f),a),mul(f,b))
    def xyz(a,b,c):
        n=N('ShaderNodeCombineXYZ'); [put(v,n.inputs[i]) for i,v in enumerate((a,b,c))]; return n.outputs[0]
    def sep(v): n=N('ShaderNodeSeparateXYZ'); L(v,n.inputs[0]); return n.outputs[:3]
    def vadd(a,b): n=N('ShaderNodeVectorMath',operation='ADD'); put(a,n.inputs[0]); put(b,n.inputs[1]); return n.outputs[0]
    def choose(sock,names):
        n=N('GeometryNodeMenuSwitch',data_type='INT'); n.enum_items.clear()
        for i,q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value=i
        L(gi[sock],n.inputs[0]); return n.outputs[0]
    def pick(idx,*v):
        n=N('GeometryNodeIndexSwitch',data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; L(idx,n.inputs[0]); [put(q,n.inputs[i+1]) for i,q in enumerate(v)]; return n.outputs[0]
    choose_1=choose('End 1',ENDS); ro=gt(choose_1,3.5)
    W,T,R=gi['Width'],gi['Thickness'],gi['Bend radius']
    # path lengths are measured on the outside face, so bends get enough detail
    half=mul(gi['Length'],.5); sd=[]; PSI=math.radians(284)
    for k in '12':
        Rk=sw(ro,R,mul(gi['Pin width'],.535)) if k=='1' else R; Ro=add(Rk,T)
        A=gi[f'Arm {k}']; th=mul(gi[f'Angle {k}'],gt(A,1e-5)); t=mn(mul(R,m('TANGENT',mul(th,.5))),mul(half,.9)); free=mx(sub(A,t),0.)
        if k=='1': th=sw(ro,th,PSI); t=mul(t,sub(1.,ro)); free=mul(free,sub(1.,ro))
        d0=sub(half,t); be=add(d0,mul(Ro,th)); U=add(be,free); sd.append(dict(th=th,d0=d0,be=be,free=free,U=U,R=Rk,Ro=Ro))
    a,b=sd; roll=mul(a['Ro'],PSI); cut=add(a['Ro'],mn(.0009,mul(a['Ro'],.2))); flatten=lambda v:mul(v,sub(1.,ro))
    # the flat sheet, told where it will bend
    n=N('GeometryNodeGroup'); n.node_tree=sheet; I_=n.inputs
    for q in('Width','Thickness','Edge radius','Tip length','Taper','Hole rows','Hole size','Hole margin','Other half','Seed','Unevenness','Hammer marks','Edge wear','Pitting','Metal','Detail','End 2'): L(gi[q],I_[q])
    for q,v in {'Length':add(a['U'],b['U']),'Flap 1':a['free'],'Fold 1':flatten(sub(a['be'],a['d0'])),'Flap 2':b['free'],'Fold 2':sub(b['be'],b['d0']),'Holes':gi['Holes in the middle'],'Holes per flap':gi['Holes per arm'],'Tabs':mul(ro,gi['Knuckles']),'Tab length':add(roll,cut),'Roll length':mul(ro,roll),'Shift':mul(sub(sw(ro,a['d0'],a['U']),b['d0']),.5)}.items(): L(v,I_[q])
    e=N('GeometryNodeIndexSwitch',data_type='MENU'); [e.index_switch_items.new() for _ in ENDS[2:]]; L(choose_1,e.inputs[0]); L(e.outputs[0],I_['End 1'])
    for i,q in enumerate(ENDS): e.inputs[i+1].default_value='Square' if q=='Rolled' else q
    menu.default_value='Hero'; menus[0].default_value=menus[1].default_value='Leaf'   # the choices only exist once linked
    # bend it: s is the distance along the sheet and h the height above the face that touches the wood
    x,y,h=sep(N('GeometryNodeInputPosition').outputs[0]); s=add(x,mul(sub(b['U'],a['U']),.5)); right=gt(s,0.); P=lambda k:sw(right,a[k],b[k]); u=ab(s); sgn=sw(right,-1.,1.)
    R,Ro=P('R'),P('Ro'); ph=cl(div(sub(u,P('d0')),Ro),0.,P('th')); sn_,cs_=m('SINE',ph),m('COSINE',ph); run=mx(sub(u,P('be')),0.)
    x=add(mn(u,P('d0')),mul(R,sn_),mul(run,cs_),mul(h,sn_)); z=add(mul(R,sub(cs_,1.)),mul(run,sn_,-1.),mul(h,cs_)); up=mul(ro,sub(1.,right)); x=sw(up,x,add(mn(u,P('d0')),mul(sub(Ro,h),sn_))); z=sw(up,z,sub(Ro,mul(sub(Ro,h),cs_)))
    fin=N('GeometryNodeSetPosition'); L(n.outputs[0],fin.inputs['Geometry']); L(xyz(mul(x,sgn),y,z),fin.inputs['Position']); L(fin.outputs[0],N('NodeGroupOutput').inputs[0]); return g
def new(name,g,col,**k):
    o=bpy.data.objects.new(name,bpy.data.meshes.new(name)); col.objects.link(o); md=o.modifiers.new('Metal strap','NODES'); md.node_group=g; setin(md,**k); return o
def setin(md,**k):
    ids={s.name:s.identifier for s in md.node_group.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT'}
    for n,v in k.items(): getattr(md.properties.inputs,ids[n.replace('_',' ')]).value=v
