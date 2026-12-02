"""Photo-led small machines for build_machines.py. Local front is -Y, dimensions in metres.
Loaded into the Part builder's namespace, like the other Saga geometry libraries. The
catalogue envelopes and the dimensions inferred from photos are distinguished in MACHINES.md.
No image, logo texture or downloaded mesh is used.
"""
import math
from typing import TYPE_CHECKING

import bmesh
import bpy
from mathutils import Matrix, Vector

if TYPE_CHECKING:  # Executed in this namespace at run time, not imported twice.
    from build_machines import M, Part, _cone, _obox, _prism_xz, _rounded_poly, _tube, mat

def _rr(x0,x1,y0,y1,r):
    """Rounded rectangular footprint, CCW with matching stations for nested rings."""
    r=min(r,(x1-x0)/2,(y1-y0)/2)
    return [(cx+r*math.cos(a),cy+r*math.sin(a))
            for cx,cy,start in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180))
            for a in (math.radians(start+90*j/8) for j in range(9))]


def _skin(p,m,loops,closed=False,cap_start=True):
    bm=p.bm(m); rings=[[bm.verts.new(x) for x in loop] for loop in loops]; n=len(rings[0]); faces=[]
    for a,b in zip(rings,rings[1:]+(rings[:1] if closed else [])):
        for i in range(n): faces.append(bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])))
    if not closed:
        if cap_start: faces.append(bm.faces.new(rings[0][::-1]))
        faces.append(bm.faces.new(rings[-1]))
    bmesh.ops.recalc_face_normals(bm,faces=faces)


def _layer(p,m,rows,closed=False,cap_start=True):
    # One sculpted shell, not stacks of coincident boxes. Row = bounds, corner radius, height.
    _skin(p,m,[[(x,y,z) for x,y in _rr(*rect)] for *rect,z in rows],closed,cap_start)


def _pad(p,m,x0,x1,y0,y1,z0,z1,r,lip=.002):
    lip=min(lip,(z1-z0)/3,r/3)
    _layer(p,m,[(x0+cut,x1-cut,y0+cut,y1-cut,r-cut,z) for cut,z in
                ((lip,z0),(0,z0+lip),(0,z1-lip),(lip,z1))])


def _legend(p,m,body,loc,size,tilt=90):
    """Small original typeset legends in Blender's built-in face; bake into the Part."""
    cv=bpy.data.curves.new('Machine legend','FONT');cv.body=body;cv.align_x='CENTER';cv.align_y='CENTER';cv.size=size;cv.resolution_u=3
    ob=bpy.data.objects.new('Machine legend',cv);bpy.context.scene.collection.objects.link(ob)
    eo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=eo.to_mesh(); bm=p.bm(m)
    T=Matrix.Translation(loc) @ Matrix.Rotation(math.radians(tilt),4,'X')
    vs=[bm.verts.new(T @ v.co) for v in mesh.vertices]
    for f in mesh.polygons: bm.faces.new([vs[i] for i in f.vertices])
    eo.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cv)


def flashforge_finder():
    """420 mm Finder. Open moulded frame (not glazed), sliding build plate on rear Z guide."""
    p=Part(); body=mat('Finder_Graphite','#343439',.48);red=mat('Finder_Red','#D82B35',.32,coat=.2)
    rim=mat('Finder_Inner','#222428',.52);silver=M['chrome']; w=.420
    _layer(p,red,[(.010,.410,.010,.410,.039,0),(.005,.415,.005,.415,.039,.005),(0,w,0,w,.040,.021)])
    _pad(p,body,0,w,0,w,.021,.052,.040,.002)
    _pad(p,rim,.028,.392,.030,.390,.050,.055,.014)
    # Each moulded curved corner spans a quarter of the casing; its inner opening rounds at the top and sill.
    for sx,sy in ((0,0),(1,0),(1,1),(0,1)):
        loops=[]
        for z,fl in ((.040,.020),(.047,.011),(.056,.004),(.068,0),(.318,0),(.326,.003),(.335,.010),(.344,.020)):
            outline=[(.040,0),(.054+fl,0),(.054+fl,.021),(.038,.029),(.029,.038),(.021,.054+fl),(0,.054+fl),(0,.040)]
            outline += [(.040+.040*math.cos(math.pi+i*math.pi/2/10),.040+.040*math.sin(math.pi+i*math.pi/2/10)) for i in range(1,10)]
            loops.append([(w-x if sx else x,w-y if sy else y,z) for x,y in outline]);
        _skin(p,body,loops)
    def ring(m,rows):_layer(p,m,rows,True)
    ring(body,[(0,w,0,w,.040,.335),(0,w,0,w,.040,.359),(.039,.381,.041,.379,.012,.359),(.039,.381,.041,.379,.012,.335)])
    ring(red,[(0,w,0,w,.040,.359),(0,w,.002,.418,.041,.367),(.002,.418,.008,.412,.042,.381),(.006,.414,.018,.402,.042,.399),(.014,.406,.035,.385,.038,.416),(.021,.399,.046,.374,.035,.420),(.044,.376,.073,.356,.018,.420),(.045,.375,.073,.356,.017,.398),(.037,.383,.040,.381,.012,.359)])
    # Inclined panel tangent to the moulded crown. Baseline angle follows its front rise.
    R=Matrix.Rotation(math.radians(-35),3,'X'); c=Vector((.210,.0136,.391))
    for m,dy,sz in ((rim,0,(.098,.002,.042)),(mat('Finder_LCD','#18232E',.27),-.0015,(.088,.0015,.038))):
        _obox(p,m,c+R @ Vector((0,dy,0)),sz,R)
    _obox(p,body,c+R @ Vector((.065,-.001,0)),(.011,.004,.013),R)
    # Back spine, vertical guides, cantilevered holder and removable blue build surface.
    _pad(p,body,.055,.365,.361,.413,.048,.361,.012);p.box(rim,.119,.301,.351,.364,.055,.352)
    for x in (.145,.275):p.cyl(silver,(x,.339,.057),(x,.339,.348),.005,20)
    p.cyl(M['galv'],(.21,.341,.055),(.21,.341,.348),.004,20)
    p.box(body,.128,.292,.300,.348,.111,.160,bevel=.005)
    for x in (.143,.277):p.box(body,x-.010,x+.010,.106,.330,.124,.139,bevel=.003)
    _pad(p,body,.110,.310,.084,.300,.139,.150,.009)
    _pad(p,mat('Finder_BlueBed','#177BC1',.66),.115,.305,.089,.295,.150,.152,.005)
    for x in (.136,.284):p.cyl(M['grey'],(x,.107,.119),(x,.107,.133),.009,16)
    _legend(p,M['mat_blue'],'FLASHFORGE',(.210,.0838,.145),.010)
    for x in (.052,.368):p.cyl(silver,(x,.046,.361),(x,.365,.361),.004,16)
    for y in (.186,.223):p.cyl(silver,(.042,y,.367),(.377,y,.367),.004,20)
    _pad(p,rim,.220,.273,.172,.244,.334,.393,.009);_cone(p,M['brass'],(.246,.205,.319),(.246,.205,.335),.001,.006)
    _tube(p,body,[(.245,.212,.393),(.249,.267,.412),(.280,.324,.413),(.299,.360,.384)],.003)
    return p


def loklik_impress_auto_2_smart():
    """Bubble Blue, closed drawer/platen raised. Deep dimension along the slide."""
    p=Part(); blue=mat('ImPress_BubbleBlue','#BCD5E0',.31,coat=.22);dark=mat('ImPress_Drawer','#323237',.40)
    pad=mat('ImPress_Pad','#63626A',.87);mid=.2225
    _layer(p,blue,[(.004,.441,.003,.537,.032,0),(0,.445,0,.540,.034,.006),(.003,.442,.002,.538,.034,.038),(.009,.436,.008,.532,.032,.047)])
    for x in (.090,.355):_pad(p,dark,x-.018,x+.018,.040,.411,.045,.070,.006)
    _pad(p,dark,.013,.432,.013,.421,.066,.100,.030,.005)
    _pad(p,pad,.027,.418,.020,.413,.100,.115,.026,.006)
    _pad(p,M['label'],.199,.246,.019,.023,.100,.108,.001,.0005)
    _pad(p,M['black'],.032,.413,.027,.408,.154,.164,.025,.003)
    _layer(p,blue,[(.025,.420,.021,.414,.033,.164),(.022,.423,.020,.415,.036,.170),(.025,.420,.023,.412,.034,.179),(.033,.412,.031,.405,.031,.189),(.042,.403,.041,.396,.029,.193)])
    _pad(p,dark,.138,.307,.103,.360,.192,.223,.020,.003)
    # One bent C-profile: rear column grows into the overhead actuator housing; no floating top.
    outline=_rounded_poly([(.095,.222),(.403,.222),(.428,.205),(.433,.047),(.519,.047),(.519,.224),(.510,.260),(.485,.277),(.110,.277),(.094,.262)], [.009,.027,.020,.006,.008,.024,.024,.025,.022,.015])
    _skin(p,blue,[[(x,.318+(y-.318)*sy,.161+(z-.161)*sz) for y,z in outline]
                  for x,sy,sz in ((.112,.94,.93),(.114,.965,.97),(.121,.992,.993),(.132,1,1),(.313,1,1),(.324,.992,.993),(.331,.965,.97),(.333,.94,.93))])
    # Raised flip screen, with a typeset preset rather than a photographed screen.
    R=Matrix.Rotation(math.radians(-32),3,'X');c=Vector((mid,.208,.301));_obox(p,blue,c,(.125,.009,.062),R)
    face=c+R @ Vector((0,-.0053,0));_obox(p,mat('ImPress_LCD','#ABBAC8',.25),face,(.106,.001,.047),R)
    for i,(s,y) in enumerate((('Custom 1',.013),('160 C    20 s',-.003))):
        q=face+R @ Vector((0,-.0007,y));_legend(p,M['dark'],s,q,.009,58)
    _legend(p,mat('ImPress_Ink','#7694A3',.5),'LOKLiK',(mid,-.0002,.021),.018)
    return p


def cricut_easypress2():
    """9-inch square variant inferred from lab photo; square heat face, through-grip and insulating base."""
    p=Part();wh=mat('EasyPress_Ivory','#F4F1EB',.34,coat=.16);rasp=mat('EasyPress_Raspberry','#AB3448',.42);grey=M['dark'];c=.139
    _pad(p,grey,0,.278,0,.278,0,.019,.039,.004)
    _pad(p,M['black'],.014,.264,.014,.264,.018,.023,.034)
    _pad(p,M['chrome'],c-.1125,c+.1125,c-.1125,c+.1125,.021,.026,.025)
    _layer(p,wh,[(.014,.264,.014,.264,.038,.025),(.011,.267,.011,.267,.039,.031),(.012,.266,.012,.266,.040,.057),(.015,.263,.015,.263,.042,.076),(.023,.255,.023,.255,.045,.095),(.029,.249,.029,.249,.044,.100),(.040,.238,.059,.218,.026,.100),(.039,.239,.058,.219,.025,.089)],True)
    # One concave berry-coloured well spanning both openings; white bridge supported on its flanks.
    _layer(p,rasp,[(.038,.240,.057,.220,.024,.092),(.042,.236,.061,.216,.026,.078),(.050,.228,.066,.210,.030,.061),(.060,.218,.073,.203,.034,.054)],cap_start=False)
    _pad(p,rasp,.032,.246,.119,.157,.088,.098,.010)
    _pad(p,wh,.029,.249,.116,.160,.095,.103,.013,.003)
    _pad(p,grey,.120,.158,.218,.243,.100,.1015,.004,.0004)
    _pad(p,mat('EasyPress_LCD','#899294',.25),.123,.155,.221,.240,.1015,.102,.003,.0001)
    for x,y,s in ((.071,.229,'O'),(.092,.223,'T'),(.094,.237,'t'),(.173,.222,'-'),(.173,.237,'+'),(.197,.229,'C')):
        p.cyl(M['grey'],(x,y,.0999),(x,y,.1005),.0065,24);p.cyl(wh,(x,y,.1005),(x,y,.1010),.0058,24);_legend(p,grey,s,(x,y,.1012),.0055,0)
    _legend(p,grey,'Cricut',(c,.044,.1004),.015,0)
    return p


def creality_cr_scan_lizard():
    """155 × 84 × 46 head, observed silver three-optic cluster. Mini tripod open for storage."""
    p=Part();wh=mat('Lizard_Porcelain','#F0F0ED',.34,coat=.20);trim=mat('Lizard_OpticBezel','#AEB8C0',.24,metal=.78);lens=mat('Lizard_Optics','#0E1D30',.10,coat=.8)
    cx,cy,z=.09,.086,.127
    for a in (30,150,270):
        u=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));v=Vector((-u.y,u.x,0));loops=[]
        for dist,h,span,thick in ((.014,.071,.007,.003),(.020,.067,.011,.005),(.073,.011,.010,.004),(.081,.0035,.007,.0035)):
            center=Vector((cx,cy,h))+u*dist; loops.append([center+v*(span*math.cos(t))+Vector((0,0,thick*math.sin(t))) for t in (math.tau*k/16 for k in range(16))])
        _skin(p,wh,loops)
    for m,r,z0,z1 in ((wh,.012,.006,.014),(M['galv'],.008,.014,.105),(wh,.014,.063,.075),(wh,.014,.104,z)):
        p.cyl(m,(cx,cy,z0),(cx,cy,z1),r,28)
    p.cyl(wh,(cx-.016,cy,.113),(cx-.024,cy,.113),.005,18)
    rows=[]
    for dz,dx,dy,r in ((0,.012,.012,.014),(.003,.006,.006,.018),(.009,.002,.002,.021),(.019,0,0,.024),(.028,0,0,.024),(.037,.003,.003,.022),(.044,.009,.009,.019),(.046,.014,.014,.015)):
        rows.append((cx-.0775+dx,cx+.0775-dx,cy-.036+dy,cy+.042-dy,r,z+dz))
    _layer(p,wh,rows)
    for side in (-1,1):
        for k in range(3):
            x=cx+side*(.0774-.0006*abs(k-1)); y=cy-.014+k*.002
            _obox(p,M['dark'],Vector((x,y+.021,z+.019+k*.0035)),(.00045,.039-k*.002,.0012),Matrix.Identity(3))
    center=z+.019;pts=_rounded_poly([(cx-.039,center),(cx-.034,center+.008),(cx,center+.020),(cx+.034,center+.008),(cx+.039,center),(cx+.034,center-.008),(cx,center-.019),(cx-.034,center-.008)],[.007]*8)
    _prism_xz(p,trim,pts,cy-.041,cy-.032,.0007)
    for x,r in ((cx-.028,.0074),(cx,.016),(cx+.028,.0074)):
        p.cyl(trim,(x,cy-.042,center),(x,cy-.040,center),r,36);p.cyl(M['black'],(x,cy-.0421,center),(x,cy-.0419,center),.0069 if x==cx else .0061,32);p.cyl(lens,(x,cy-.0422,center),(x,cy-.0421,center),.0054,32)
    _legend(p,M['dark'],'CREALITY',(cx,cy+.004,z+.0461),.013,0)
    return p


def eazao_zero():
    """Zero with separate electric putter. Frame envelope excludes the feeder and hose."""
    p=Part(); wh=mat('Eazao_Enamel','#EEECE7',.32,coat=.16); metal=M['chrome']; dark=M['black'];blue=mat('Eazao_Fitting','#2158A2',.38)
    for x in (.066,.329):
        for y in (.033,.270):p.cyl(M['rubber'],(x,y,0),(x,y,.012),.011,20)
    outline=_rounded_poly([(0,.010),(.300,.010),(.300,.067),(.068,.067),(.002,.027)],[.003,.003,.004,.002,.003])
    _skin(p,wh,[[(x,y,z) for y,z in outline] for x in (.043,.350)])
    R=Matrix.Rotation(math.atan2(.040,.066),3,'X');center=Vector((.290,.035,.049))
    _obox(p,dark,center,(.062,.044,.002),R);_obox(p,mat('Eazao_Display','#19232B',.16),center+R @ Vector((0,0,.00135)),(.053,.035,.0006),R)
    _obox(p,dark,center+Vector((.042,0,0)),(.004,.034,.0025),R)
    # Tower is open on its inward face: folded front, outside and back, not a painted-on slot.
    sect=[(.232,.076),(.345,.076),(.350,.083),(.350,.248),(.344,.256),(.232,.256),(.232,.239),(.330,.239),(.330,.093),(.232,.093)]
    pts=_rounded_poly(sect,[.003,.006,.006,.006,.006,.003,.002,.002,.002,.002]);_skin(p,wh,[[(x,y,z) for x,y in pts] for z in (.067,.493)])
    _pad(p,wh,.231,.350,.076,.256,.491,.500,.012)
    _legend(p,dark,'eazao',(.290,.0758,.405),.031)
    for y in (.125,.209):p.cyl(metal,(.253,y,.070),(.253,y,.489),.005,20)
    p.cyl(M['galv'],(.271,.169,.073),(.271,.169,.485),.004,20)
    for x in (.081,.187):p.cyl(metal,(x,.072,.077),(x,.288,.077),.0045,16)
    _pad(p,wh,.050,.228,.078,.266,.086,.110,.006)
    _pad(p,mat('Eazao_BuildBoard','#BD975F',.7),.054,.224,.085,.255,.110,.114,.003,.0008)
    # Cantilever and carriage. The nozzle is parked immediately above the existing vase job.
    ex,ey=.142,.141
    _pad(p,wh,0,.261,.160,.204,.258,.304,.004);_pad(p,wh,ex-.025,ex+.025,.143,.207,.252,.308,.003)
    for x in (.008,.239):
        for z in (.264,.298):p.cyl(metal,(x,.1595,z),(x,.1605,z),.0025,12)
    p.cyl(wh,(ex,ey,.248),(ex,ey,.310),.014,32)
    for z in (.248,.305,.364):_pad(p,wh if z==.305 else metal,ex-.021,ex+.021,ey-.020,ey+.020,z,z+.006,.004)
    for dx in (-.015,.015):
        for dy in (-.014,.014):p.cyl(M['brass'],(ex+dx,ey+dy,.311),(ex+dx,ey+dy,.367),.0022,12)
    p.cyl(metal,(ex,ey,.311),(ex,ey,.362),.009,24);_pad(p,dark,ex-.021,ex+.021,ey-.021,ey+.021,.369,.401,.004);_pad(p,metal,ex-.021,ex+.021,ey-.021,ey+.021,.401,.406,.004)
    _cone(p,mat('Eazao_Tip','#657B43',.5),(ex,ey,.228),(ex,ey,.248),.0012,.005)
    _tube(p,dark,[(ex+.018,ey,.391),(.190,.142,.372),(.205,.161,.370),(.247,.172,.401)],.002)
    # External barrel along the depth of the bench and mechanically supported at both ends.
    a=Vector((-.141,.051,.037));b=Vector((-.100,.243,.041));axis=(b-a).normalized()
    p.cyl(metal,a,b,.027,36)
    for v in (a,b):
        _pad(p,M['galv'],v.x-.035,v.x+.035,v.y-.009,v.y+.009,0,.072,.003)
    _pad(p,dark,b.x-.027,b.x+.027,b.y-.022,b.y+.024,.070,.106,.004)
    p.cyl(blue,a-axis*.016,a-axis*.006,.037*.28,20);p.cyl(blue,(ex-.021,ey,.284),(ex-.013,ey,.284),.007,20)
    feed=mat('Eazao_FeedLine','#B1B2A8',.25,coat=.42)
    _tube(p,feed,[a-axis*.016,(-.183,.006,.062),(-.159,.028,.127),(-.053,.072,.221),(.052,.103,.276),(ex-.021,ey,.284)],.004)
    # Hollow, twisted lobes: the print remains, but has a wall instead of flat solid shelves.
    clay=mat('Clay_Raw','#D8CBB6',.92);loops=[]
    for k in range(97):
        t=k/96; rad=.030+.010*math.sin(math.pi*2*t+.1)+.004*t;z=.114+.110*t
        loops.append([(ex+(rad+.004*math.cos(6*a-4*t)+.00055*math.cos(math.pi*k))*math.cos(a),ey+(rad+.004*math.cos(6*a-4*t)+.00055*math.cos(math.pi*k))*math.sin(a),z) for a in (math.tau*j/60 for j in range(60))]);
    inner=[[(ex+(x-ex)*.90,ey+(y-ey)*.90,z+.0001) for x,y,z in ring] for ring in reversed(loops)]
    _skin(p,clay,loops+inner,True)
    return p


def _floral(p,x,y,z,r,ink):
    """Original simplified flower linework in the positions of the purple printed panels."""
    shape=[(x+r*(.68+.30*math.cos(9*a))*math.cos(a),y,z+r*(.68+.30*math.cos(9*a))*math.sin(a)) for a in (math.tau*k/72 for k in range(73))]
    for u,v in zip(shape,shape[1:]): p.cyl(ink,u,v,r*.038,6)
    p.cyl(ink,(x,y+.00015,z),(x,y-.00015,z),r*.13,16)
