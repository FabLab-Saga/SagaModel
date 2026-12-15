"""Vacuum forming and sublimation; sectional cavities in place of painted apertures."""
from math import radians,sin,cos
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from build_machines import Part, M, mat
    from fleet_form import _deck,_block,_ring_z,_shaft,_mark,_wire,_move_part,_profile,_v
    from fleet_motion import _frame
    from machine_shells import _skin


def cricut_mug_press():
    p=Part();white=M['white'];mint=mat('Mug_Liner','#AECFC9',.43);steel=M['chrome'];gray=M['grey']
    _deck(p,M['dark'],5,270,4,153,0,5,67,1)
    _deck(p,white,0,275,0,157,4,21,76,3)
    # A C-section in plan leaves the handle slot and the top of the heater open.
    cx,cy=77,78
    def arc(r,a):return cx+r*cos(radians(a)),cy+r*sin(radians(a))
    # Parallel-sided handle slot. A circular lower return closes into the foot of the cup recess.
    def sector(m,R,r,z,Z,half):
        from math import asin,degrees
        rings=[]
        for dz,part in ((0,.02),(3,.46),(9,.77),(16,.94),(23,1),(Z-z-3,1),(Z-z,1.06)):
            def edge(radius):
                opening=degrees(asin(half*part/radius))
                return [arc(radius,-90+opening+(360-2*opening)*i/44) for i in range(45)]
            rings.append([_v((x,y,z+dz)) for x,y in edge(R)+edge(r)[::-1]])
        _skin(p,m,rings)
    sector(white,77,49,20,165,29);sector(mint,49,44,22,162,20)
    _shaft(p,M['dark'],(cx,cy,21),(cx,cy,22),44,32)
    # Join the right end to the two tangents of the heater without filling its bore.
    def right(m,z,Z,inset,shoulder):
        path=[(cx+76.5*cos(radians(a)),cy+76.5*sin(radians(a))) for a in range(90,-91,-6)]
        def outline(t):
            outer=[(197+(78-t)*cos(radians(a)),78+(78-t)*sin(radians(a))) for a in range(-90,91,6)]
            return [(113,t)]+outer+[(113,157-t)]
        _skin(p,m,[[_v((x,y,zz)) for x,y in path+outline(t)] for t,zz in ((inset,z),(inset,Z-2),(shoulder,Z))])
    right(white,20,151,0,.55)
    right(M['dark'],151,153,1,1)
    right(white,153,165,.6,2.8)
    _shaft(p,steel,(144,126,152),(156,126,152),5)
    _mark(p,gray,'cricut',205,-.25,76,18)
    _ring_z(p,gray,235,79,165,165.5,8,9.2)
    for i in range(5):_shaft(p,gray,(173+i*8,80,165),(173+i*8,80,165.5),1.55,8)
    # The project's existing printed sample stays beside the heater.
    _shaft(p,white,(335,78,0),(335,78,6),40,32)
    _ring_z(p,white,335,78,5,96,37,41,32)
    _ring_z(p,M['spools'][2],335,78,20,80,40.9,41.5,32)
    _wire(p,white,[(373,78,75),(386,78,74),(389,78,60),(388,78,38),(373,78,28)],4,4)
    return _move_part(p,y=-2)


def mayku():
    p=Part();shell=mat('Mayku_Base','#D5D7D6',.41);grey=mat('Mayku_Grey','#363337',.67)
    gold=mat('Mayku_Yellow','#F2B705',.36);dark=mat('Mayku_Bed','#2E3033',.65);alu=M['chrome']
    _deck(p,dark,9,265,13,451,0,10,22,2)
    _deck(p,grey,0,274,0,466,8,82,24,5)
    _deck(p,shell,5,269,6,456,82,90,22,2)
    _deck(p,dark,31,243,77,289,90,94,9,1)
    # 200 square platen. Crossed slats leave actual clear gaps over the plenum.
    for i in range(36):
        u=i*5.6
        _block(p,M['grey'],37+u,39.7+u,83,283,94,95)
        _block(p,M['grey'],37,237,83+u,85.7+u,95,96)
    for z,m in ((90,shell),(97,alu)):_frame(p,m,12,262,58,308,z,z+7,16.5,13)
    _shaft(p,dark,(34,-2,44),(34,1,44),10,20)
    _shaft(p,gold,(34,-6,44),(34,-1,44),8,20)
    for x in (136,218):
        _shaft(p,grey,(x,-2,45),(x,2,45),17,20)
        _shaft(p,gold,(x,-12,45),(x,0,45),14,24)
        _block(p,dark,x-1,x+1,-12.3,-11.5,51,57)
        for j in range(-4,5):
            a=radians(j*27);dx=x+22*sin(a);dz=45+22*cos(a)
            _shaft(p,shell,(dx,-.5,dz),(dx,.4,dz),1.1,6)
    _mark(p,shell,'mayku',78,-.25,43,12)
    for x in (28,246):
        _shaft(p,alu,(x,347,90),(x,347,256),7,20)
        _shaft(p,grey,(x,347,90),(x,347,111),14,20)
        _block(p,alu,x-9,x+9,296,348,97,104)
        X=-22 if x<100 else 253
        _deck(p,gold,X,X+45,118,244,96,111,7,1)
    _deck(p,grey,0,274,0,466,240,312,18,5)
    _frame(p,dark,10,264,12,454,237,243,14,19)
    _deck(p,dark,23,251,42,304,236,241,9,1)
    for x in range(42,238,15):_shaft(p,grey,(x,55,235),(x,290,235),3,8)
    # Recessed lid panel with narrow reveal. Vents are on the cheek, not across the roof.
    _frame(p,grey,5,269,5,461,312,315,9,22)
    _frame(p,dark,13,261,13,453,312,314,2,15)
    _deck(p,grey,15,259,15,451,308,313,13,1)
    # Paired triangular transfer on the flat roof. The right grille is below the rolled edge.
    badge=p.bm(M['black'])
    for tri in (((114,218),(136,218),(136,247)),((138,247),(138,218),(160,218))):
        badge.faces.new([badge.verts.new(_v((u,v,313.18))) for u,v in tri])
    for y in range(332,414,6):_block(p,M['black'],273,274.15,y,y+2,260,293)

    # Raised locking loops flank the heater; the lower frame stays seated.
    for x in (-22,258):
        _frame(p,gold,x,x+40,130,238,224,234,9,11)
        _block(p,grey,x+10,x+31,163,205,232,244,3)
    _frame(p,shell,12,262,58,308,227,237,18,16)
    for x in (28,246):
        _shaft(p,grey,(x,347,219),(x,347,239),14,20)
        _block(p,shell,x-11,x+11,294,347,226,236)
    return p