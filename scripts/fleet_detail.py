"""Operator-side details on the existing machine frames. Dimensions here are in mm.

These use the Part & materials of the main builder. The teaching assets retain
all motion groups and offsets; the added routes are for their saved poses only.
"""
from math import pi, sin, cos
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from mathutils import Vector
    from build_machines import M, mat, _cone
    from machine_shells import _skin
    from fleet_form import _block, _shaft, _ring_z, _wire, _deck, _mark, _v, _profile
    from fleet_motion import _fan


def _socket(p, m, x, z, section, n=20):
    """Turn a (depth,radius) section about the front-to-back axis."""
    _skin(p,m,[[_v((x+r*cos(2*pi*j/n),y,z+r*sin(2*pi*j/n)))
                for j in range(n)] for y,r in section],closed=True)


def mk3_drive(p, x, z):
    black,metal,orange=M['black'],M['chrome'],M['orange']
    # Keep the carriage and both belt strands aligned when X moves for a print.
    for h in (z+16,z+30):
        _block(p,black,66,432,261,264,h-3,h+3)
    for xx in (62,434):
        _shaft(p,metal,(xx,247,z+23),(xx,267,z+23),8,16)
    for xx in (160,340):
        for y in (151,327):
            _shaft(p,black,(xx,y,35),(xx,y+29,35),10)
            _block(p,black,xx-9,xx+9,y,y+29,41,49)
            _shaft(p,metal,(xx,y+6,54),(xx,y+6,58),5)
    _block(p,black,247,253,50,499,17,20)
    _block(p,black,229,271,452,490,0,35,2)
    _block(p,black,234,265,150,180,20,48,2)
    _block(p,black,x-26,x+26,197,210,z-11,z+48,3)
    _fan(p,x,197,z+24,19)
    _socket(p,M['dark'],x,z+24,[(194,21),(196,22),(198,22),(198,19),(194,19)])
    _shaft(p,metal,(x,240,z-39),(x,240,z-29),6,16)
    _block(p,metal,x-8,x+9,232,248,z-44,z-38,1)
    _cone(p,M['brass'],_v((x,240,z-50)),_v((x,240,z-44)),.0004,.0038,12)
    # A separate forward-facing blower and angled duct leaving a clear nozzle.
    _shaft(p,black,(x+25,194,z-10),(x+25,212,z-10),17,20)
    _fan(p,x+25,194,z-10,13)
    _profile(p,orange,x+9,x+29,[(193,z-21),(200,z-32),(221,z-44),(233,z-44),(228,z-36),(211,z-16)],2)
    _mark(p,M['white'],'PRUSA',169,309.7,376,23)
    for u in range(11):
        xg=140+22*u
        _block(p,M['grey'],xg-.24,xg+.24,118,124,64,64.06)
        _block(p,M['grey'],128,134,131+22*u,131.48+22*u,64,64.06)
    for u in (154,346):_block(p,metal,u-5,u+5,112,119,60,64,1)
    _wire(p,black,[(365,349,59),(384,381,70),(395,429,98),(401,447,79),(403,461,58)],3.2)
    _wire(p,black,[(x,240,z+137),(x,245,z+158),(250,253,415),(250,273,470)],1.3,19)


def max_drive(p,front,rear):
    black,steel=M['black'],M['chrome']
    for x in (159,491):
        _block(p,M['alu'],x-10,x+10,40,rear-3,55,75)
        _block(p,black,x-2,x+2,41,rear-5,75,76)
        for y in (148,444):
            _shaft(p,black,(x-15,y,78),(x+15,y,78),9,14)
            _shaft(p,steel,(x-17,y,78),(x+17,y,78),4)
            _shaft(p,steel,(x,y,89),(x,y,100),6,16)
    for x in (40,610):
        _block(p,black,x-17,x+17,484,519,76,115,2)
        _shaft(p,steel,(x,505,114),(x,505,130),8)
        _block(p,black,x-7,x+7,498,526,670,685,2)
        _block(p,steel,x-9,x+9,481,501,470,498)
    for x in (41,609):
        _block(p,black,x-3,x+3,518,521,122,691)
        _block(p,M['alu'],x-16,x+16,491,523,433,537,2)
        for z in (443,528):
            _shaft(p,black,(x,467,z),(x,493,z),11,16)
            _shaft(p,steel,(x,465,z),(x,468,z),4,10)
    _block(p,black,61,590,481,486,486,493)
    _block(p,black,285,341,475,490,467,513,2)
    _fan(p,313,409,470,23)
    _block(p,steel,304,322,431,449,407,421,1)
    _cone(p,M['brass'],_v((313,440,400)),_v((313,440,407)),.0006,.005)
    _wire(p,black,[(321,490,485),(392,512,521),(493,517,520),(598,509,482)],5,18)
    _wire(p,black,[(303,456,534),(272,460,634),(167,464,658),(77,466,598),(60,478,510)],6,25)


def finder_drive(p):
    dark,steel=M['black'],M['chrome']
    for x in (52,368):
        _block(p,dark,x-11,x+11,171,238,350,377,3)
        _block(p,dark,x-6,x-3,42,367,369,375)
        _shaft(p,steel,(x,55,359),(x,55,377),8)
    _block(p,dark,51,370,220,223,375,380)
    _block(p,dark,228,264,188,225,329,339,3)
    _shaft(p,steel,(246,205,322),(246,205,330),8,16)
    for x in (145,210,275):
        for z in (54,343):_block(p,dark,x-9,x+9,331,365,z,z+11,1)
    _fan(p,246,172,358,17)
    _profile(p,M['grey'],227,265,[(172,350),(174,338),(188,325),(198,325),(188,340),(185,350)],2)
    for x in (145,275):_shaft(p,steel,(x,339,105),(x,339,161),9)
    # Handle over the projecting edge of the removable tray.
    for x in (159,261):_block(p,dark,x-6,x+6,63,91,132,145,2)
    _deck(p,dark,153,267,56,70,130,145,6,2)
    _mark(p,M['white'],'Finder',210,55.8,137,11)


def stitch(p, x, embroidery):
    chrome,ink=M['chrome'],M['dark']
    # The two feet have different clearance over the jersey and the embroidery hoop.
    z=83 if embroidery else 78
    _shaft(p,chrome,(x,85,97),(x,85,81 if embroidery else 77.65),.65,8)
    _shaft(p,chrome,(x+12,97,89),(x+12,97,z+2),3)
    _block(p,chrome,x-8,x+15,91,100,z,z+4,1)
    for u in (-6,6):_profile(p,chrome,x+u-2.5,x+u+2.5,[(66,z+4),(71,z),(98,z),(98,z+3),(72,z+3),(66,z+6)],.6)
    _block(p,ink,x-13,x+13,75,96,111,118,2)
    _shaft(p,chrome,(x,85,104),(x,85,114),5)
    _shaft(p,chrome,(x-7,78,101),(x+7,78,101),3,10)
    _block(p,ink,x+99,x+111,114,134,295,320,2)
    _block(p,chrome,x-19,x-16,42,63,291,307,1)
    thread=mat('SE600_Feed','#64475D',.58)
    _wire(p,thread,[(x+142,113,330),(x+86,93,312),(x-17,49,305),(x-23,33,250),
                     (x-21,33,137),(x-5,58,109),(x,84,96),(x,85,z)],.54,12)
    if embroidery:
        _block(p,M['white'],x+190,x+238,29.33,30.03,181,224)
        for i in range(7):
            v=i*pi/3+pi/6;dx,dz=(0,0) if i==6 else (12*cos(v),12*sin(v))
            _shaft(p,M['spools'][i%3],(x+214+dx,29.18,202+dz),(x+214+dx,29.45,202+dz),5.5,6)
        for i in range(4):_block(p,M['white'],x+245,x+267,29.3,30.1,183+i*11,190+i*11)
        return
    for x0 in (x+194,x+211,x+228,x+245):
        for k in range(4):
            _shaft(p,ink,(x0+3*k,29.6,196+5*(k%2)),(x0+3*(k+1),29.6,201-5*(k%2)),.8,5)
    _block(p,M['grey'],x+193,x+266,29.4,30.1,215,219)
    _block(p,M['lcd'],x+189,x+194,29.5,30.1,180,225)
    _block(p,M['lcd'],x+194,x+270,29.55,30.1,180,190)
    for k in range(8):_block(p,M['white'],x+195+9*k,x+200+9*k,29.4,30.1,184,188)


def _jersey_sample(p):
    """Jersey on the plate, with the loose back corner draped down to the bench.

    The work face under the needles stays at z=72.5. The lower surface on the
    bench is level with the feet (-4 before the common base translation).
    """
    import bmesh
    bm = p.bm(mat('Fabric_Jersey', '#3F5E8C', .9))
    verts, boundary = {}, {}
    def point(x,y,z):
        key = (x,y,z)
        if key not in verts:
            verts[key] = bm.verts.new(_v(key))
        return verts[key]
    def panel(front, back):
        # Each section goes from the inside of the bend to the outside.
        a,b,c,d = front[0],front[1],back[1],back[0]
        bm.faces.new([a[0], b[0], c[0], d[0]])
        bm.faces.new([d[1], c[1], b[1], a[1]])
        for u,v in ((a,b),(b,c),(c,d),(d,a)):
            key = frozenset((u[0],v[0]))
            if key in boundary: del boundary[key]
            else: boundary[key] = u,v
    def strip(x0,z0,x1,z1,y,Y):
        return tuple((point(x0,t,z0),point(x1,t,z1)) for t in (y,Y))
    def span(seq):
        for a,b in zip(seq,seq[1:]): panel(a,b)
    for y,Y,z,Z in ((50,120,71.5,71.5),(120,139,71.5,70),(139,153,70,70),(153,205,70,70)):
        panel([(point(x,y,z),point(x,y,z+1)) for x in (10,97.9)],
              [(point(x,Y,Z),point(x,Y,Z+1)) for x in (10,97.9)])
    def fold(x,z,u,v):
        return strip(x,z,u,v,153,205)
    stations = [fold(10,70,10,71)]
    for i in range(1,10):
        s,c=sin(i*pi/18),cos(i*pi/18)
        stations.append(fold(10-18*s,52+18*c,10-19*s,52+19*c))
    for i in range(10):
        c,s=cos(i*pi/18),sin(i*pi/18)
        stations.append(fold(-23+15*c,11-15*s,-23+14*c,11-14*s))
    stations.append(fold(-100,-4,-100,-3))
    span(stations)
    for u,v in boundary.values(): bm.faces.new([u[0],u[1],v[1],v[0]])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # The overlocked edge follows the outgoing cloth, clear of the knife.
    edge=mat('Thread_White','#F2F2F2',.6)
    _skin(p,edge,[[_v((x,y,z+t)) for x,t in ((90,0),(97.9,0),(97.9,.35),(90,.35))]
                  for y,z in ((79,72.5),(120,72.5),(139,71),(205,71))])


def serge(p):
    steel,ink=M['chrome'],M['dark']
    _block(p,steel,72,88,64,74,99,114,1)
    for x in (78,82):_shaft(p,steel,(x,70,73),(x,70,103),.68,8)
    _shaft(p,steel,(90,91,76),(90,91,151),3.1)
    _block(p,steel,68,99,78,99,73,77,1)
    for x in (70,87):_profile(p,steel,x,x+6,[(43,77),(52,73),(84,73),(84,77),(54,77),(44,81)],.7)
    _block(p,ink,99,106,57,75,74,106,1)
    _block(p,steel,98,102,53,76,72,99)
    for i in range(4):
        x=133+i*44;top=270-2.3*i
        _profile(p,ink,x-12,x+12,[(39,top-27),(39,top+12),(43,top+16),(43,top-27)],1)
        _block(p,ink,x-11,x-9,38,41,156,top-13)
        _wire(p,steel,[(x,29,top),(x-9,35,top-18),(x-9,37,155),(x-12,33,143),(117,26,144-i*4),(85,43,133-i*5),(80,69,95)],.52,13)
        _ring_z(p,ink,70+i*65,252,80,85,12,28,16)
    _block(p,M['grey'],121,315,19.3,21,89,91)
    _block(p,M['grey'],302,304,19.4,21,91,150)


def press_lever(p, pivot, red, black):
    # Spring seat and pivot of the existing paired links, not a new hinge pose.
    _shaft(p,black,(143,511,337),(287,511,337),12,18)
    for x in (155,275):
        _shaft(p,M['galv'],(x-12,387,450),(x+12,387,450),8,16)
        _shaft(p,black,(x,463,315),(x,511,337),9)
    for u in (169,261):
        top=pivot((u/1000,.340,.193));p0=Vector((u/1000,.386,.449))
        p.cyl(M['galv'],top,p0,.006,12)
        for k in range(10):p.cyl(black,top.lerp(p0,k/12),top.lerp(p0,(k+.28)/12),.011,12)
    _mark(p,M['white'],'160   20',340,498.2,477,27)
    for j,char in enumerate(('−','+','T','O')):_mark(p,M['white'],char,287+j*35,498.1,392,10)
