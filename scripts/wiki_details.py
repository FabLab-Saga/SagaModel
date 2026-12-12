"""Detail passes for the existing wiki-based machine assemblies. Dimensions in mm."""
from math import cos, sin, pi
from mathutils import Vector


def _v(xyz):
    return Vector(xyz) * .001


def _block(p,m,x,X,y,Y,z,Z,r=0):
    assert X>x and Y>y and Z>z, (x,X,y,Y,z,Z)
    p.box(m,x*.001,X*.001,y*.001,Y*.001,z*.001,Z*.001,r*.001)


def _shaft(p,m,a,b,r,n=12):
    p.cyl(m,_v(a),_v(b),r*.001,seg=n)


def _ring_z(p,m,x,y,z,Z,r,R,n=24):
    _skin(p,m,[[_v((x+d*cos(2*pi*i/n),y+d*sin(2*pi*i/n),v)) for i in range(n)]
               for d,v in ((R,z),(R,Z),(r,Z),(r,z))],closed=True)


def _mark(p,m,text,x,y,z,pt,tilt=90):
    _legend(p,m,text,_v((x,y,z)),pt*.001,tilt)


def _wire(p,m,pts,r,step=12):
    _tube(p,m,[_v(q) for q in pts],r*.001,seg=8,step=step*.001)


def _window_mix(m, opacity):
    # Use a constant branch; retain the previous attenuation on single-layer shields.
    s=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    s.inputs['Alpha'].default_value=1
    # A constant transparent branch also gives Explorer's opacity reader a value.
    nt=m.node_tree
    mix=next((n for n in nt.nodes if n.type=='MIX_SHADER'),None)
    if mix is None:
        mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent')
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(s.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
    mix.inputs[0].default_value=opacity
    return m


def epilog_stand(p,white,trim,inside):
    # Open-front well between the stock side towers; not the wiki's solid front.
    for x,X in ((158,191),(864,897)):_block(p,white,x,X,10,70,84,373,2)
    _block(p,white,158,897,10,820,84,113,3)
    _block(p,inside,190,865,25,818,113,118)
    _block(p,white,158,897,10,820,365,388,2)
    _block(p,white,158,897,10,26,388,756)
    for x in (188,860):_block(p,trim,x,x+7,21,817,118,365)
    _block(p,trim,191,864,740,750,118,365)
    _block(p,trim,190,865,9,22,362,372)
    _block(p,trim,159,895,9,11,386,388)
    for x in range(244,825,18):_block(p,inside,x,x+1.5,103,710,771,774)


def collector_bend(floor):
    """Keep the installed rise. Sweep two tangent arcs down to the FT100 socket.

    The wiki path is in cm; the working coordinates here are in mm. The unobserved
    part of the flexible route is an estimate. Table origin and stock stay put.
    """
    pts=[10*Vector(v) for v in floor['route']]
    run=[0.]
    for a,b in zip(pts,pts[1:]):run.append(run[-1]+(b-a).length)
    assert len(pts)==60 and (pts[-1]-Vector((-620,3280,1200))).length<.1
    old=[p+Vector((-339,-690,-80))*(.5-.5*cos(pi*s/run[-1])) for p,s in zip(pts,run)]
    path=old[:45]
    def bend(a,b,c):
        p=path[-1]
        for j in range(1,19):
            t=j/18;u=1-t
            path.append(u**3*p+3*u*u*t*a+3*u*t*t*b+t**3*c)
    q=Vector((-540,2594,914)); tangent=Vector((-115,0,112))
    bend(path[-1]+(path[-1]-path[-2]).normalized()*296,q-tangent,q)
    # X = inlet room Y minus table origin Y, Y = table origin X minus inlet room X.
    port=Vector((16720-17679,24090-21500,1120))
    bend(q+tangent,port+Vector((198,0,0)),port+Vector((60,0,0)))
    path.append(port)
    return dict(floor,route=[tuple(v/10) for v in path])


def cnc_hose(p, source, hose):
    # Follow actual curved sections instead of distributing hoops on a straight chord.
    for e in source['meshes']:
        if e['name'] not in ('hose.foot.live','hose.live'):continue
        path=[Vector(q)*.01 for q in e['route']];pitch=.035;phase=0
        for a,b in zip(path,path[1:]):
            if (b-a).length<.0001:continue
            t=(b-a).normalized();length=(b-a).length
            while phase<length:
                c=a+phase*t;p.cyl(hose,c-.003*t,c+.003*t,.052,14);phase+=pitch
            phase-=length
    # The yellow crossbar attaches at the outer faces of the two gantry end plates.
    plates=[e for e in source['meshes'] if e['name'] in ('endplate.far','endplate.near')]
    assert len(plates)==2
    left,right=sorted(plates,key=lambda e:e['F']['o'][1]);ys=(left['F']['o'][1]*10,(right['F']['o'][1]+right['s1'])*10)
    datum=left['F']['o'][0]*10;bar=datum+505;paint=mat('SB_Crossbar','#E4BF3C',.44)
    for y in ys:
        _block(p,M['black'],datum+63,datum+151,y-13,y+13,997,1093,4)
        _block(p,paint,datum+96,bar+13,y-12,y+12,1045,1072,3)
        _block(p,paint,bar-13,bar+13,y-12,y+12,1045,1103,3)
    _block(p,paint,bar-13,bar+13,ys[0],ys[1],1077,1104,4)
    # The stock is already at 904, 4 mm above the teaching deck.
    _block(p,M['mdf'],955,3440,705,1964,900,904)
    _ring_z(p,M['dark'],1941,1266,971,985,50,81,36)
    _ring_z(p,M['black'],1941,1266,963,975,66,80,36)
    for i in range(48):
        a=2*pi*i/48;x=1941+71*cos(a);y=1266+71*sin(a)
        _shaft(p,M['black'],(x,y,927),(x,y,967),4.0,6)
    for z in (1090,1210,1260,1290):_block(p,M['grey'],1895,1987,1189,1192,z,z+6)


def srm_air(p,cut):
    # Both spindle bodies follow the same saved wiki offsets.
    x,z=(183.9,3.3) if cut else (123.9,0)
    _wire(p,M['black'],[(x+13,235,324+z),(x+22,242,353),(x+54,282,369),(320,321,345),(359,338,271)],3.6,13)
    for h in (225,234,243,252):_block(p,M['dark'],x-13,x+13,208,210,z+h,z+h+2)
    _ring_z(p,M['chrome'],x,230,185+z,190+z,8,12,20)
    for x in (70,381):
        _shaft(p,M['grey'],(x,105,408),(x,121,408),10,16)
        _shaft(p,M['chrome'],(x,100,408),(x,107,408),5,16)
    _block(p,M['dark'],76,375,11.95,17,74,81,1.2)
    _block(p,M['grey'],108,342,11.6,13,78,79.4,.3)


def xtool_lead(p):
    _wire(p,M['rubber'],[(-160,116,32),(-161,145,28),(-148,215,5.55),(-94,306,4.55),
                         (-48,343,5.55),(-11,330,28),(8,328,46)],3.4,12)
    _shaft(p,M['rubber'],(-160,113,32),(-160,137,32),6)
    _shaft(p,M['black'],(-5,328,46),(17,328,46),7)
    for x in range(20,239,12):
        for y,Y in ((21,135),(195,293)) if 80<x<172 else ((21,293),):
            _block(p,M['dark'],x,x+3,y,Y,18.9,19.35)
    _mark(p,M['white'],'xTool',127,.6,8,11)
