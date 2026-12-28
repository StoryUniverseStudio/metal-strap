"""Builds the parametric Metal strap node group: flat, L-shaped or U-shaped. Imported by the other scripts."""
import bpy,math
def build():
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
    def rnd(i,a=0.,b=1.):
        c=N('FunctionNodeInputInt'); c.integer=i; n=N('FunctionNodeRandomValue',data_type='FLOAT'); f=[s for s in n.inputs if s.type=='VALUE']; f[0].default_value=a; f[1].default_value=b; L(c.outputs[0],n.inputs['ID']); L(gi['Seed'],n.inputs['Seed']); return [o for o in n.outputs if o.type=='VALUE'][0]
    def choose(sock,names):
        n=N('GeometryNodeMenuSwitch',data_type='INT'); n.enum_items.clear()
        for i,q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value=i
        L(gi[sock],n.inputs[0]); return n.outputs[0]
    def pick(idx,*v):
        n=N('GeometryNodeIndexSwitch',data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; L(idx,n.inputs[0]); [put(q,n.inputs[i+1]) for i,q in enumerate(v)]; return n.outputs[0]
    lvl=choose('Detail',('Hero','Standard','Background')); menu.default_value='Hero'; tips=[choose('End 1',('Square','Rounded','Pointed','Leaf','Rolled')),choose('End 2',('Square','Rounded','Pointed','Leaf'))]; ro=gt(tips[0],3.5); tips[0]=mul(tips[0],sub(1.,ro)); less=lambda a,b:m('LESS_THAN',a,b); eq=lambda a,b:m('COMPARE',a,b,.1)
    for q in menus: q.default_value='Leaf'
    hero=pick(lvl,1.,0.,0.); mid=pick(lvl,1.,1.,0.); back=sub(1.,mid)
    W,T,R=gi['Width'],gi['Thickness'],gi['Bend radius']; r=mn(gi['Edge radius'],mn(mul(T,.45),mul(W,.2)))
    # path lengths are measured on the outside face, so bends get enough detail
    half=mul(gi['Length'],.5); sd=[]; PSI=math.radians(284)
    for k in '12':
        f1=ro if k=='1' else 0.; Rk=sw(ro,R,mul(gi['Pin width'],.535)) if k=='1' else R; Ro=add(Rk,T)
        A=gi[f'Arm {k}']; th=mul(gi[f'Angle {k}'],gt(A,1e-5)); t=mn(mul(R,m('TANGENT',mul(th,.5))),mul(half,.9)); free=mx(sub(A,t),0.)
        if k=='1': th=sw(ro,th,PSI); t=mul(t,sub(1.,ro)); free=mul(free,sub(1.,ro))
        d0=sub(half,t); be=add(d0,mul(Ro,th)); U=add(be,free); tl=mn(gi['Tip length'],mul(sw(gt(A,1e-5),half,free),.9)); sd.append(dict(th=th,d0=d0,be=be,free=free,U=U,tl=tl,R=Rk,Ro=Ro))
    a,b=sd; Lt=add(a['U'],b['U'])
    # a rolled end: v runs from the middle of the eye, and is negative round the roll. The notches between knuckles reach v = cut
    Kn=gi['Knuckles']; cw_=div(W,Kn); room=mn(.0005,mul(cw_,.06)); roll=mul(a['Ro'],PSI); cut=add(a['Ro'],mn(.0009,mul(a['Ro'],.2))); start=gi['Other half']; end=add(half,b['U'])
    ke=pick(lvl,3.,1.,0.); nrow=mx(m('ROUND',div(Lt,pick(lvl,.0009,.0032,1.))),1.); ncol=mx(m('ROUND',div(W,pick(lvl,.0009,.0040,10.))),1.)
    nr=pick(lvl,add(nrow,6.),add(nrow,2.),13.); nc=pick(lvl,add(ncol,6.),add(ncol,2.),1.)
    kr=pick(lvl,3.,1.,1.); body_=sub(end,cut); step=pick(lvl,.0009,.0032,1.)
    secs=[(kr,mul(roll,-1.),sub(r,roll)),(mx(m('ROUND',div(roll,step)),pick(lvl,24.,8.,1.)),sub(r,roll),0.),(pick(lvl,4.,1.,1.),0.,cut),(kr,cut,add(cut,r)),(mx(m('ROUND',div(body_,step)),2.),add(cut,r),sub(end,r)),(kr,sub(end,r),end)]
    mc=mx(m('ROUND',div(cw_,pick(lvl,.0009,.0040,10.))),1.); kc=pick(lvl,3.,1.,0.); cell=add(mc,mul(kc,2.))
    nr=sw(ro,nr,pick(lvl,add(*[q[0] for q in secs]),add(*[q[0] for q in secs]),13.)); nc=sw(ro,nc,mul(cell,Kn))
    gr=N('GeometryNodeMeshGrid'); gr.inputs[0].default_value=1.; gr.inputs[1].default_value=1.; L(add(nr,1.),gr.inputs[2]); L(add(nc,1.),gr.inputs[3])
    px,py,_=sep(N('GeometryNodeInputPosition').outputs[0]); i=m('ROUND',mul(add(px,.5),nr)); j=m('ROUND',mul(add(py,.5),nc)); ke1=mx(ke,1.)
    ring=lambda i,n,size,rr:add(mul(div(mn(i,ke),ke1),rr),mul(div(cl(sub(i,ke),0.,n),n),sub(size,mul(rr,2.))),mul(div(mx(sub(sub(i,ke),n),0.),ke1),rr))
    keys=[mul(a['U'],-1.),*(sub(mul(a['tl'],f),a['U']) for f in(.38,.79,1.))]
    keys+=[mul(mn(q,sub(a['U'],a['tl'])),-1.) for q in(a['be'],mul(add(a['be'],a['d0']),.5),a['d0'])]+[mn(q,sub(b['U'],b['tl'])) for q in(b['d0'],mul(add(b['be'],b['d0']),.5),b['be'])]+[sub(b['U'],mul(b['tl'],f)) for f in(1.,.79,.38)]+[b['U']]
    for q,v in enumerate((*(mul(roll,-z) for z in(1.,.8,.6,.4,.2)),0.,cut)): keys[q]=sw(ro,keys[q],sub(v,half))
    v=mul(roll,-1.); q=i
    for n,z0,z1 in secs: v=add(v,mul(cl(div(q,n),0.,1.),sub(z1,z0))); q=sub(q,n)
    s=sw(back,sw(ro,sub(ring(i,nrow,Lt,r),a['U']),sub(v,half)),pick(i,*keys)); v=add(s,half); past=sw(ro,1.,cl(div(sub(v,cut),.02),0.,1.))
    s0=sw(ro,mul(a['U'],-1.),sub(cut,half)); wide=lambda s:mul(W,sub(1.,mul(gi['Taper'],cl(div(sub(s,s0),sub(b['U'],s0)),0.,1.)))); Wl=wide(s)
    right=gt(s,0.); P=lambda k:sw(right,a[k],b[k]); u=ab(s); U=P('U'); de=sub(U,u); tl=P('tl')
    s3=[rnd(q,0.,60.) for q in(1,2,3)]
    def noise(sx,sy,det,o=0.,src=None):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.; n.inputs['Detail'].default_value=det; q=src or(s,0.,0.); L(xyz(add(mul(q[0],sx),s3[0],o),add(mul(q[1],sy),s3[1]) if q[1]!=0. else s3[1],add(mul(q[2],7.),s3[2]) if q[2]!=0. else s3[2]),n.inputs['Vector']); return mul(sub(n.outputs[0],.5),2.4)
    # outline
    t=div(de,tl); qd=cl(div(de,mul(Wl,.5)),0.,1.); tip=sw(right,tips[0],tips[1]); H=math.pi/2
    leaf=mul(m('POWER',mx(m('SINE',mul(mn(div(t,.5),1.),H)),0.),.9),sub(1.,mul(gauss(div(sub(t,.79),.12)),.45)))
    f=mx(pick(tip,1.,m('SQRT',mx(sub(1.,mul(sub(1.,qd),sub(1.,qd))),0.)),m('POWER',cl(t,0.,1.),.8),leaf),.06)
    hw=mul(Wl,.5,f,add(1.,mul(noise(28,0,1,5.),gi['Unevenness'],.05,mid,past))); rl=mn(r,mul(hw,.6))
    y=sw(back,sub(ring(j,ncol,mul(hw,2.),rl),hw),mul(py,2.,hw)); ci=mn(m('FLOOR',div(add(j,.001),cell)),sub(Kn,1.)); jj=sub(j,mul(ci,cell)); k1=mx(kc,1.); rc=mn(r,mul(cw_,.2))
    lay=add(mul(div(mn(jj,kc),k1),rc),mul(div(cl(sub(jj,kc),0.,mc),mc),sub(cw_,mul(rc,2.))),mul(div(mx(sub(sub(jj,kc),mc),0.),k1),rc)); y=sw(ro,y,mul(div(sub(add(mul(ci,cw_),lay),mul(W,.5)),mul(W,.5)),hw))
    # nail holes: evenly spaced in the middle and in each arm
    arm=gt(u,mul(add(P('d0'),P('be')),.5)); mg=gi['Hole margin']; n=m('ROUND',sw(arm,gi['Holes in the middle'],gi['Holes per arm'])); hasarm=gt(P('th'),0.)
    lo=sw(arm,mul(mn(sub(a['d0'],mg),mul(a['d0'],.9)),-1.),mn(add(P('be'),mg),sub(U,mul(P('free'),.5)))); hi=sw(arm,mn(sub(b['d0'],mg),mul(b['d0'],.9)),mx(sub(U,mg),sub(U,mul(P('free'),.5))))
    lo=sw(mul(ro,sub(1.,arm)),lo,mn(add(sub(cut,half),mx(mul(gi['Hole size'],2.),.006)),hi))
    one=gt(1.5,n); ce=mul(add(lo,hi),.5); lo,hi=sw(one,lo,ce),sw(one,hi,ce); gap=mx(div(sub(hi,lo),mx(sub(n,1.),1.)),1e-6); v=sw(arm,s,u)
    c=add(lo,mul(cl(m('ROUND',div(sub(v,lo),gap)),0.,mx(sub(n,1.),0.)),gap)); dv=sub(v,c); rows=gi['Hole rows']; hh=mul(mx(sub(mul(wide(sw(arm,c,mul(c,sw(right,-1.,1.)))),.5),mul(gi['Hole size'],1.8)),0.),gt(rows,1.5)); g2=mx(div(mul(hh,2.),mx(sub(rows,1.),1.)),1e-6); dy=sub(y,sub(mul(cl(m('ROUND',div(add(y,hh),g2)),0.,sub(rows,1.)),g2,gt(rows,1.5)),hh)); hd=m('SQRT',add(mul(dv,dv),mul(dy,dy),1e-12)); hr=mul(gi['Hole size'],.5); on=mul(gt(n,.5),mid); hd=add(hd,mul(sub(1.,on),9.))
    set0=N('GeometryNodeSetPosition'); L(gr.outputs[0],set0.inputs['Geometry']); L(xyz(s,y,0.),set0.inputs['Position'])
    cap=N('GeometryNodeCaptureAttribute',domain='POINT'); names=('s','y','hw','rl','hd','dv','dy','j'); [cap.capture_items.new('FLOAT',q) for q in names]; L(gr.outputs[0],cap.inputs[0]); [L(q,cap.inputs[k]) for k,q in zip(names,(s,y,hw,rl,hd,dv,dy,j))]; L(cap.outputs[0],set0.inputs['Geometry']); C=cap.outputs
    fc=N('GeometryNodeCaptureAttribute',domain='FACE'); [fc.capture_items.new('FLOAT',q) for q in('cell','v')]; L(set0.outputs[0],fc.inputs[0]); L(m('FLOOR',div(C['j'],cell)),fc.inputs['cell']); L(add(C['s'],half),fc.inputs['v']); mine=lambda q:eq(m('MODULO',q,2.),start)
    dl=N('GeometryNodeDeleteGeometry',domain='FACE'); L(fc.outputs[0],dl.inputs[0]); L(gt(add(less(C['hd'],hr),mul(ro,less(fc.outputs['v'],cut),sub(1.,mine(fc.outputs['cell'])))),.5),dl.inputs[1])
    # a little room between knuckles
    own=mn(m('FLOOR',div(add(C['j'],.001),cell)),sub(Kn,1.)); base=mine(own); own=sub(own,mul(less(sub(C['j'],mul(own,cell)),.5),sub(1.,base))); midc=mul(sub(add(own,.5),mul(Kn,.5)),cw_); rel=div(sub(C['y'],midc),mul(cw_,.5)); vC=add(C['s'],half)
    ins=N('GeometryNodeSetPosition'); L(dl.outputs[0],ins.inputs['Geometry']); L(gt(mul(ro,less(vC,sub(cut,1e-6))),.5),ins.inputs['Selection']); L(xyz(0.,mul(room,-.5,rel,sw(gt(rel,0.),gt(own,.5),less(own,sub(Kn,1.5)))),0.),ins.inputs['Offset'])
    en=N('GeometryNodeInputMeshEdgeNeighbors').outputs[0]; ev=N('GeometryNodeFieldOnDomain',data_type='FLOAT',domain='EDGE'); L(m('LESS_THAN',en,1.5),ev.inputs[0]); rim=N('GeometryNodeCaptureAttribute',domain='POINT'); rim.capture_items.new('FLOAT','rim'); L(ins.outputs[0],rim.inputs[0]); L(ev.outputs[0],rim.inputs['rim'])
    near=mul(gt(rim.outputs['rim'],.01),gt(add(hr,.006),C['hd']),gt(sub(C['hw'],ab(C['y'])),1e-6),sw(ro,1.,gt(vC,add(cut,1e-5)))); k=div(hr,C['hd'])
    sn=N('GeometryNodeSetPosition'); L(rim.outputs[0],sn.inputs['Geometry']); L(gt(near,.5),sn.inputs['Selection']); qx,qy,_=sep(N('GeometryNodeInputPosition').outputs[0]); sg=sw(gt(qx,0.),-1.,1.); armc=gt(ab(C['s']),mul(add(sw(gt(C['s'],0.),a['d0'],b['d0']),sw(gt(C['s'],0.),a['be'],b['be'])),.5))
    L(xyz(mul(C['dv'],sub(k,1.),sw(armc,1.,sg)),mul(C['dy'],sub(k,1.)),0.),sn.inputs['Offset'])
    c2=N('GeometryNodeCaptureAttribute',domain='POINT'); [c2.capture_items.new('FLOAT',q) for q in('S','Y','D')]; L(sn.outputs[0],c2.inputs[0]); qx,qy,_=sep(N('GeometryNodeInputPosition').outputs[0]); L(qx,c2.inputs['S']); L(qy,c2.inputs['Y']); L(sw(gt(near,.5),C['hd'],hr),c2.inputs['D'])
    # give it thickness: walls appear round the outline and through every hole
    ex=N('GeometryNodeExtrudeMesh'); L(c2.outputs[0],ex.inputs['Mesh']); L(xyz(0.,0.,1.),ex.inputs['Offset']); ex.inputs['Offset Scale'].default_value=.01; [setattr(q,'default_value',False) for q in ex.inputs if q.name=='Individual']
    cs=N('GeometryNodeCaptureAttribute',domain='FACE'); cs.capture_items.new('FLOAT','wall'); L(ex.outputs[0],cs.inputs[0]); L(ex.outputs['Side'],cs.inputs['wall'])
    fl=N('GeometryNodeFlipFaces'); L(c2.outputs[0],fl.inputs[0]); jn=N('GeometryNodeJoinGeometry'); L(cs.outputs[0],jn.inputs[0]); L(fl.outputs[0],jn.inputs[0]); mg_=N('GeometryNodeMergeByDistance'); L(jn.outputs[0],mg_.inputs[0]); mg_.inputs['Distance'].default_value=4e-6
    s,y,D,wall=c2.outputs['S'],c2.outputs['Y'],c2.outputs['D'],cs.outputs['wall']; top=gt(sep(N('GeometryNodeInputPosition').outputs[0])[2],.005)
    right=gt(s,0.); u=ab(s); sgn=sw(right,-1.,1.); src=(s,y,top); un=gi['Unevenness']
    d=mn(mul(sub(C['hw'],ab(y)),.92),sub(P('U'),u)); v=add(s,half); flat=sw(ro,1.,cl(div(v,cut),0.,1.)); dc=mx(sub(mul(sub(cw_,room),.5),ab(sub(C['y'],midc))),0.); d=sw(ro,d,sw(gt(vC,sub(cut,1e-6)),mn(dc,add(v,roll)),mn(d,add(sub(v,cut),mul(base,9.))))); d=mx(d,0.); dh=mx(sub(D,hr),0.); wn=add(.6,mul(noise(45,45,2,9.,src),.7)); we=mul(gi['Edge wear'],mx(wn,0.)); rr=mn(mul(C['rl'],add(1.,mul(we,.9))),mul(T,.48))
    def fillet(d,rr): e=mx(sub(rr,d),0.); return sub(rr,m('SQRT',mx(sub(mul(rr,rr),mul(e,e)),0.)))
    drop=mul(add(fillet(d,rr),fillet(dh,mul(rr,.7)),mul(gauss(div(dh,.0022)),.00022,gt(5.,D))),mid)
    def vor(cell,off,smooth):
        n=N('ShaderNodeTexVoronoi',voronoi_dimensions='2D',feature='SMOOTH_F1' if smooth else 'F1'); n.inputs['Scale'].default_value=1.; n.inputs['Randomness'].default_value=.9
        if smooth: n.inputs['Smoothness'].default_value=.18
        w1=noise(60,60,1,off+3.,src); L(xyz(add(div(s,cell),s3[0],mul(w1,.35)),add(div(y,cell),s3[1],mul(top,9.),off),0.),n.inputs['Vector']); return n
    hv=vor(.0125,1.,True).outputs['Distance']; ham=mul(sub(mul(hv,hv),.40),.0023,gi['Hammer marks'],add(.65,mul(noise(18,18,1,14.,src),.6)),mid)
    pn=N('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=1.; pn.inputs['Detail'].default_value=2.; L(xyz(add(mul(s,520.),s3[1]),add(mul(y,520.),s3[2]),mul(top,5.)),pn.inputs['Vector']); area=cl(add(.35,noise(22,22,2,31.,src)),0.,1.); pit=mul(cl(mul(sub(pn.outputs[0],sub(.66,mul(area,.12))),9.),0.,1.),gi['Pitting'],hero,gt(d,mul(rr,1.6)))
    wav=mul(add(mul(noise(14,14,2,40.,src),.09),mul(noise(130,130,2,44.,src),.018)),T,un,mid)
    curl=mul(ro,sub(1.,flat)); h=sw(top,add(drop,mul(sub(0.,ham),.35,flat),mul(curl,sub(mul(pit,.00026),add(wav,mul(ham,.6))))),add(T,mul(add(wav,ham),flat),mul(drop,-1.),mul(pit,-.00028,flat))); h=sw(top,mx(h,mul(curl,-.0004)),mx(h,mul(T,.4)))
    ywob=mul(noise(7,0,1,50.,(s,0.,0.)),un,.0016,mn(div(W,.03),2.),mid,sw(ro,1.,cl(div(sub(v,cut),.02),0.,1.)))
    R,Ro=P('R'),P('Ro'); ph=cl(div(sub(u,P('d0')),Ro),0.,P('th')); sn_,cs_=m('SINE',ph),m('COSINE',ph); run=mx(sub(u,P('be')),0.)
    x=add(mn(u,P('d0')),mul(R,sn_),mul(run,cs_),mul(h,sn_)); z=add(mul(R,sub(cs_,1.)),mul(run,sn_,-1.),mul(h,cs_)); up=mul(ro,sub(1.,right)); x=sw(up,x,add(mn(u,P('d0')),mul(sub(Ro,h),sn_))); z=sw(up,z,sub(Ro,mul(sub(Ro,h),cs_)))
    cw=N('GeometryNodeCaptureAttribute',domain='POINT'); ns=('wear','cav','U','V','top'); [cw.capture_items.new('FLOAT',q) for q in ns]; L(mg_.outputs[0],cw.inputs[0])
    ew=mul(cl(add(gauss(div(d,add(rr,.0004))),mul(gauss(div(dh,.0009)),.6)),0.,1.),we,1.5,mid); ho=mul(h,wall)
    for q,k in zip((ew,pit,s,y,h),ns): L(q,cw.inputs[k])
    fin=N('GeometryNodeSetPosition'); L(cw.outputs[0],fin.inputs['Geometry']); L(xyz(mul(x,sgn),add(y,ywob),z),fin.inputs['Position']); geo=fin.outputs[0]
    def store(n,val,dt,dom):
        nonlocal geo
        q=N('GeometryNodeStoreNamedAttribute',data_type=dt,domain=dom); q.inputs['Name'].default_value=n; L(geo,q.inputs['Geometry']); L(val,q.inputs['Value']); geo=q.outputs[0]
    o=cw.outputs
    store('UVMap',xyz(add(o['U'],mul(o['top'],wall),rnd(21,0.,3.)),add(o['V'],mul(o['top'],wall),rnd(22,0.,3.)),0.),'FLOAT2','CORNER'); store('wear',cl(o['wear'],0.,1.),'FLOAT','POINT'); store('cavity',cl(o['cav'],0.,1.),'FLOAT','POINT')
    n=N('GeometryNodeSetMaterial'); L(geo,n.inputs['Geometry']); L(gi['Metal'],n.inputs['Material']); geo=n.outputs[0]
    n=N('GeometryNodeSetShadeSmooth'); L(geo,n.inputs[0]); L(gt(mid,.5),n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); L(n.outputs[0],N('NodeGroupOutput').inputs[0]); return g
def new(name,g,col,**k):
    o=bpy.data.objects.new(name,bpy.data.meshes.new(name)); col.objects.link(o); md=o.modifiers.new('Metal strap','NODES'); md.node_group=g; setin(md,**k); return o
def setin(md,**k):
    ids={s.name:s.identifier for s in md.node_group.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT'}
    for n,v in k.items(): getattr(md.properties.inputs,ids[n.replace('_',' ')]).value=v
