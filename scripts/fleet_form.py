"""Machine profiles in millimetres; negative Y faces the operator.
Loaded after machine_shells by build_machines. One selectable root per unit.
Numbers inside the published envelopes are visual estimates, not machining data.
"""
from math import cos, sin, pi, radians
from typing import TYPE_CHECKING
import bmesh
from mathutils import Matrix, Vector
if TYPE_CHECKING:
    from build_machines import M, Part, mat, _rounded_poly, _obox, _tube, _cone, _port, spool_part, _acrylic
    from machine_shells import _skin, _pad, _legend, _rr, _layer


def _v(xyz):
    return Vector(xyz) * .001


def _block(p,m,x,X,y,Y,z,Z,r=0):
    assert X>x and Y>y and Z>z, (x,X,y,Y,z,Z)
    p.box(m,x*.001,X*.001,y*.001,Y*.001,z*.001,Z*.001,r*.001)


def _shaft(p,m,a,b,r,n=12):
    p.cyl(m,_v(a),_v(b),r*.001,seg=n)


def _profile(p,m,x,X,yz,rounding=0):
    """Solid extrusion of a side section along X; soften only the section corners."""
    if rounding:
        yz=_rounded_poly(yz,[rounding]*len(yz),seg=3)
    _skin(p,m,[[_v((u,y,z)) for y,z in yz] for u in (x,X)])


def _deck(p,m,x,X,y,Y,z,Z,r=8,lip=1):
    _pad(p,m,*[v*.001 for v in (x,X,y,Y,z,Z,r,lip)])


def _ring_z(p,m,x,y,z,Z,r,R,n=24):
    _skin(p,m,[[_v((x+d*cos(2*pi*i/n),y+d*sin(2*pi*i/n),v)) for i in range(n)]
               for d,v in ((R,z),(R,Z),(r,Z),(r,z))],closed=True)


def _bank(p,m,x,y,z,w,d,h,angle):
    _obox(p,m,_v((x,y,z)),_v((w,d,h)),Matrix.Rotation(radians(angle),3,'X'))


def _mark(p,m,text,x,y,z,pt,tilt=90):
    _legend(p,m,text,_v((x,y,z)),pt*.001,tilt)


def _wire(p,m,pts,r,step=12):
    _tube(p,m,[_v(q) for q in pts],r*.001,seg=8,step=step*.001)


def _move_part(p,x=0,y=0,z=0):
    for material,bm in p.bms.values():
        bmesh.ops.translate(bm,verts=list(bm.verts),vec=_v((x,y,z)))
    return p


def _panel(p,x,y,z,width,height,angle,body,display,ink):
    # Laminated bezel, colour strip, status group and a central readout.
    co=cos(radians(angle));si=sin(radians(angle))
    def cell(m,u,v,dep,w,h,t):
        _bank(p,m,x+u,y+v*co-dep*si,z+v*si+dep*co,w,h,t,angle)
    cell(body,0,0,0,width,height,6)
    cell(display,0,0,3.1,width*.88,height*.81,.5)
    cell(ink,-width*.23,height*.23,3.42,width*.31,height*.055,.2)
    for u in (-.27,0,.27):cell(ink,width*u,-height*.21,3.42,width*.15,height*.10,.2)


def _gs_panel(p, shell, shadow, key, bezel):
    """One continuous cream moulding; control arrangement from Roland, Part Names, Operation Panel."""
    import math
    slope=math.atan2(92,156); c=cos(slope); s=sin(slope); deg=math.degrees(slope)
    def pos(u,v,h):return (800+u,c*v-s*h,130+s*v+c*h)
    def pad(m,u,v,h,w,d,t):_bank(p,m,*pos(u,v,h),w,d,t,deg)
    def pill(m,u,v,r,h,H):_shaft(p,m,pos(u,v,h),pos(u,v,H),r,20)
    def letter(m,txt,u,v,z,sz):_mark(p,m,txt,*pos(u,v,z),sz,deg)
    # Rolled fold into the vertical face. The dark rear cheek meets its return without a ledge.
    # Flat keypad, crisper shoulder and a short recessed return at the foot.
    side=_rounded_poly([(4,12),(4,23),(0,28),(0,130),(156,222),(174,228),
                        (177,213),(13,119),(13,12)], [2,1.3,1.6,10,4,3,4,8,2],seg=8)
    _skin(p,shell,[[_v((x,y+cut*(1-y/160),z+cut*(1-z/120))) for y,z in side]
                   for x,cut in ((742,2),(742.5,.8),(744,0),(855,0),(856.5,.8),(857,2))])
    _block(p,shadow,744,858,9,14,11,14)
    glass=mat('GS24_Mono','#A5AD7D',.29)
    blue=mat('GS24_On','#638BBA',.3)
    # Operation-panel drawing GS24_3_3: register on the direction pad, scale by
    # the 115 mm face width. Pitch and legends are proportions, not service dimensions.
    pad(bezel,0,150.6,0,77,25,2.2);pad(shadow,0,150.6,1.15,74,23,.65);pad(glass,0,150.6,1.5,71,21,.35)
    for height,words in ((132,('TEST','ORIGIN','PAUSE')),(57.6,('MENU','FORCE','ENTER'))):
        for u,word in zip((-29.9,0,29.9),words):letter(shadow,word,u,height,.2,5.3)
    for u,v in [(-29.9,119.8),(0,119.8),(29.9,119.8),(0,98.5),(-23.5,84),(23.5,84),
                (0,69.8),(-29.9,48.5),(0,48.5),(29.9,48.5),(29.7,23.9)]:
        pill(key,u,v,7.25,-.25,.61);pill(blue if v==23.9 else shell,u,v,6.65,.5,1.92)
    # Thin printed direction oval and interrupted power ring, with its own power symbol.
    def arc_ink(u,v,w,h,thick,angle,steps):
        bm=p.bm(bezel)
        aa=[pi/2+angle+(2*pi-2*angle)*i/steps for i in range(steps+1)]
        vv=[[bm.verts.new(_v(pos(u+(w+d)*cos(a),v+(h+d)*sin(a),.23))) for a in aa] for d in (-thick/2,thick/2)]
        for i in range(steps):bm.faces.new((vv[0][i],vv[1][i],vv[1][i+1],vv[0][i+1]))
    arc_ink(0,84,46,23,.54,0,56)
    arc_ink(29.7,23.9,10.35,10.35,.55,.29,36)
    arc_ink(29.7,33.7,2,2,.54,.55,18)
    pad(bezel,29.7,35.25,.24,.55,3.15,.11)
    bm=p.bm(shadow)
    for u,v,a in ((-12,84,pi),(12,84,0),(0,88.4,pi/2),(0,79.6,-pi/2)):
        bm.faces.new([bm.verts.new(_v(pos(u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a),.21))) for x,y in ((2,0),(-2,2),(-2,-2))])
    pad(shadow,-18.5,23.9,.25,40,4.1,.6);pad(bezel,-18.5,23.9,1.1,6.3,5.1,2.6)
    for i in range(-4,5):pad(bezel,-18.5+i*5,28.2,.2,.5,3 if i%2==0 else 1.6,.38)
    for i,word in enumerate(('-2','-1','0','+1','+2')):letter(shadow,word,-38.5+10*i,32.5,.24,4)
    letter(shadow,'PEN FORCE',-18.5,12.2,.24,4.3)
    return pos,deg


def _gs_carriage(p,X,loaded,ivory,black,steel):
    # Captive rear shoe, forward-facing bevelled bonnet and a left-offset tool clamp.
    _block(p,black,X-28,X+31,109,150,128,175,3)
    section=_rounded_poly([(-33,143),(-33,161),(-36,165),(-36,183),(-32,188),
                           (34,188),(38,184),(38,122),(34,115),(-12,115),(-16,119),
                           (-16,130),(-27,134)],[2,1,1,2,2,2,3,4,4,2,2,2,3],seg=3)
    _skin(p,ivory,[[_v((X+5+(x-2)*scale,y,154+(z-154)*scale)) for x,z in section]
                   for y,scale in ((58,.95),(59,.98),(62,1),(106,1),(111,.96))])
    ink=mat('GS24_CarriageMark','#93A6C7',.52)
    for j in range(3):
        for i in range(-4,5):
            r=1.54-.062*i*i-(.17 if j!=1 else 0)
            _shaft(p,ink,(X+6+i*4.55,57.78,146+j*4.75),(X+6+i*4.55,58.1,146+j*4.75),r,8)
    x=X-32;y=87
    _block(p,black,x+3,x+19,73,100,113,130,1.5)
    _ring_z(p,black,x,y,112,122,6.9,10.5,16)
    _block(p,steel,x-6,x+13,75,79,112,122,.9)
    _shaft(p,M['brass'],(x,72,117),(x,79,117),4.2)
    _shaft(p,steel,(x,y,106),(x,y,133),6.7,16)
    _shaft(p,black,(x,y,123),(x,y,132),7.1)
    _shaft(p,steel,(x,y,104),(x,y,107),3)
    _shaft(p,mat('GS24_Tip','#B0B2B4',.31,.75),(x,y,100.34 if loaded else 103.2),(x,y,105),.65,10)


def vinyl(loaded=False):
    """Roland CAMM-1 GS-24, 860 × 319 × 235 mm. Removable roller base only under the roll.

    Case profiles from the lab view and catalogue; loading and control arrangement from the user manual.
    Pinch positions and stock width describe the two display poses, not factory dimensions.
    """
    p=Part();paint=mat('GS24_Charcoal','#202126',.57);end=mat('GS24_End','#202126',.54)
    rubber,rail,pale,black=[M[k] for k in ('rubber','chrome','white','black')]
    alu=mat('GS24_Rail','#777B81',.48,.43);warn=mat('GS24_Label','#E8AA31',.48)
    control=mat('GS24_Panel','#DDDCD4',.38);keys=mat('GS24_Keyface','#C7C9C7',.46)
    apron=mat('GS24_Apron','#30323A',.39);dark=mat('GS24_KeyRim','#61656B',.5)
    # Two different ends. The left cheek follows the mouth; the panel wraps down to the plinth.
    _profile(p,end,0,28,[(3,11),(3,42),(11,70),(28,87),(54,99),(98,101),(116,136),(116,183),(116,224),(134,233),(249,235),(286,221),(319,164),(319,18),(307,11)],5)
    cheek=_rounded_poly([(10,11),(10,123),(158,211),(168,225),(188,235),(250,235),
                         (284,221),(315,173),(319,125),(319,19),(307,11)],
                         [2,2,4,3,5,6,5,7,8,3,3],seg=6)
    _skin(p,end,[[_v((x,y+cut*(1-y/161),z+cut*(1-z/119))) for y,z in cheek]
                 for x,cut in ((742,1),(743,0),(855,0),(857.5,.5),(859,1.7),(860,4))])
    pos,deg=_gs_panel(p,control,black,keys,dark)
    if loaded:
        # 403 mm between centres; 12 mm wheels and about 1 mm trim on each inner edge (Roland 03_2).
        _mark(p,black,'W : 389mm',*pos(-8,150.6,1.78),7.6,deg)
    else:
        _mark(p,black,'SELECT SHEET',*pos(-4,154.6,1.78),6.4,deg)
        _mark(p,black,'*PIECE',*pos(-17,146.6,1.78),6.4,deg)
    for x in (21,827):
        for y in (40,275):_shaft(p,rubber,(x,y,0),(x,y,13),15,16)
    _profile(p,end,25,744,[(9,11),(310,11),(315,45),(275,83),(78,86),(48,77),(28,60),(16,39)],3)
    _profile(p,paint,25,742,[(116,185),(116,226),(126,232),(155,235),(250,235),(284,221),(313,177),(313,139),(286,137),(244,179),(145,183)],1.35)
    _profile(p,black,28,742,[(124,178),(124,185),(241,183),(277,140),(266,132),(215,169)])
    _block(p,end,29,742,115.3,117,218,219)
    _block(p,end,29,742,115.4,117,185,187)
    # The light grey model name is brighter than the left-hand maker mark.
    ink=mat('GS24_Transfer','#67686A',.46)
    _legend(p,ink,'Roland',_v((98,115.1,202)),.019,band=(.055,.010,0,'Roboto-Medium'))
    _block(p,ink,47,67,115,116,196,208)
    _block(p,paint,48,66,114.7,115.15,197,207)
    for z in (198,201,204):_block(p,ink,48,64,114.5,114.9,z,z+1.25)
    _legend(p,control,'CAMM-1  GS-24',_v((670,115.1,202)),.016,band=(.108,.008,.18,'Roboto-Regular'))
    _profile(p,end,58,75,[(241,202),(256,207),(292,229),(308,232),(308,223),(290,220),(256,193)],2)
    # Raised longitudinal flutes track a continuous quarter-ellipse; the sheet bends over their crests.
    arc=[(82-78*cos(i*pi/24),22+78*sin(i*pi/24)) for i in range(13)]
    def offset(v,d):return [(y+(y-82)*d/78,z+(z-22)*d/78) for y,z in v]
    _profile(p,end,27,742,[(5,12)]+offset(arc,-.60)+[(132,99.4),(132,83),(55,78),(17,43),(17,12)])
    for x in range(28,739,5):
        if loaded and 145<x<582:continue  # concealed by opaque stock
        _profile(p,apron,x,x+3.65,[(4,22),*arc[1:],(99,100),(99,99.2),*reversed(offset(arc,-.8))])
    if loaded:_profile(p,apron,145,582,arc+list(reversed(offset(arc,-1.2))))
    _block(p,black,28,742,100,103,98.6,99.2)
    _block(p,rail,28,742,103,123,96,100)
    _block(p,end,28,742,119,137,91,100)
    _profile(p,paint,27,743,[(146,100),(254,100),(311,95),(312,80),(150,81)])
    for x in range(39,740,20):
        if not loaded or x<143 or x>582:_block(p,apron,x,x+1.8,160,254,99.9,100.14)
    # Rail, dark recess behind the hardware, 31 circular fasteners, two pinch arms, raised guide rod.
    _block(p,black,27,742,152,235,119,180)
    _block(p,alu,27,742,142,164,148,157)
    _block(p,alu,27,742,140,151,156.5,158.5)
    _block(p,black,27,742,144,153,145,148.2)
    for i in range(31):
        x=48+i*22.3
        _shaft(p,black,(x,141.12,152.6),(x,142.1,152.6),2.52,10)
        _shaft(p,dark,(x,140.85,152.6),(x,141.3,152.6),1.43,8)
    _shaft(p,rail,(28,156,128),(742,156,128),3.4,16)
    _shaft(p,alu,(27,141.5,89),(742,141.5,89),9,16)
    _shaft(p,alu,(27,109,105),(742,109,105),2.15,16)
    for x in (49,129,209,289,369,449,529,609,689):_block(p,alu,x,x+9,142.5,145,145,146.5)
    for x in ((164,567) if loaded else (184,547)):
        z=110.25 if loaded else 110
        _shaft(p,dark,(x-12,141.5,89),(x+12,141.5,89),11,20)
        for side in (-1,1):
            xx=x+side*8.2
            _profile(p,black,xx-1.35,xx+1.35,[(135,111),(139,129),(156,135),(164,130),(151,111),(143,106)],1.3)
        _block(p,black,x-9,x+9,139,153,121,127,1)
        _block(p,ink,x-5,x+5,115.15,116.2,187,188.4)
        _shaft(p,rubber,(x-6,141.5,z),(x+6,141.5,z),10,20)
        _shaft(p,alu,(x-12,141.5,z),(x+12,141.5,z),3.5,12)
    _gs_carriage(p,362 if loaded else 666,loaded,pale,black,rail)
    # Operator-side label follows the curved nose, on the uncovered end of the bed.
    a=radians(38);y=82-78.65*cos(a);z=22+78.65*sin(a)
    _bank(p,warn,716,y,z,39,15,.84,52)
    for x in (705,716,727):
        _bank(p,paint,x,y-.41,z+.36,5,8,.23,52)
        _mark(p,warn,'!',x,y-.60,z+.51,8,52)
    if loaded:
        for x in (101,623):
            _profile(p,end,x,x+19,[(280,12),(296,5),(414,5),(423,11),(423,42),(405,43),(394,31),(333,31),(308,44),(290,44)])
            _block(p,rubber,x,x+19,382,415,0,6)
        for y in (339,401):_shaft(p,alu,(107,y,31),(636,y,31),10,16)
        stock=mat('GS24_Media','#19344F',.28,coat=.15)
        _shaft(p,stock,(145,370,70.2),(582,370,70.2),40,40)
        for x in (144,582):_shaft(p,pale,(x,370,70.2),(x+1,370,70.2),16,20)
        def sheet(d):return [(4-d,16),*offset(arc,d),(254,100+d),(311,101+d),(366,110.0+d),(370,110.2+d)]
        _profile(p,stock,145,582,sheet(.25)+sheet(0)[::-1])
    # Layout uses the centre of the actual occupied depth, independently of the root origin.
    return _move_part(p,-4.5,8.5 if loaded else 60.5)

def cricut(w=.584,d=.178,h=.156,body=None):
    """Open Maker and blue Maker 3. The lid hinges at the rear, not in front of the carriage."""
    p=Part();third=body is not None;W=538 if third else 584;H=151 if third else 156
    shell=body or M['white'];alu=M['chrome'];rub=M['rubber'];white=M['white'];dark=M['dark']
    li=shell if third else mat('Maker_Interior','#79746D',.36);edge=mat('Maker_Trim','#C9B39B',.28,.55) if not third else M['grey']
    _deck(p,dark,8,W-8,7,173,0,12,24,2)
    _deck(p,shell,0,W,0,178,10,36,32,4)
    _deck(p,shell,1,W-1,144,178,42,H-18,14,2)
    _block(p,li,66,W-64,140,145,45,H-20,1)
    for x in (74,W-92):_shaft(p,edge,(x,10,29),(x+18,10,29),7,16)
    for x,X in ((0,70),(W-66,W)):
        _deck(p,shell,x,X,0,166,35,H-18,26,6)
        _deck(p,edge,x+2,X-2,3,164,H-18,H-16,23,.6)
        _deck(p,shell,x+2,X-2,3,164,H-16,H-11,23,1.4)
    _ring_z(p,edge,35,57,H-11,H-3,21,25)
    _shaft(p,dark,(35,57,H-11),(35,57,H-10),21,24)
    for n,(bx,y) in enumerate(((W-53,102),(W-53,73),(W-33,73),(W-13,73))):
        _shaft(p,edge,(bx,y,H-11),(bx,y,H-9),8.5,20)
        _shaft(p,white,(bx,y,H-9),(bx,y,H-8),7.5,20)
        _mark(p,dark,('O','<>','>' if third else 'C','II')[n],bx,y,H-7.7,8,0)
    # The rounded upper corners and long tool channel are visible on the open lid.
    tilt=radians(69); axis=Vector((0,cos(tilt),sin(tilt)));normal=Vector((0,-sin(tilt),cos(tilt)))
    pts=_rounded_poly([(5,0),(W-5,0),(W-5,125),(5,125)],[9,9,30,30],seg=6)
    _skin(p,shell,[[_v(Vector((u,155,127))+axis*v+normal*d) for u,v in pts] for d in (-13,0)])
    _bank(p,li,W/2,171,184,W-48,102,3.2,69)
    # Slim rim around the accessory channel; long axis parallel to the hinge.
    for m,dep,cr in ((edge,7.25,0),(li,7.7,1.5)):
        _skin(p,m,[[_v(Vector((u,155,127))+axis*v+normal*d) for u,v in
                    _rr(55+cr,W-55-cr,99+cr,112-cr,6-cr)] for d in (dep-.65,dep)])
    _deck(p,shell,6,W-6,-130,15,22,34,12,2)
    _block(p,dark,70,W-66,8,146,34,37)
    _deck(p,shell,19,W-19,-129,9,33.6,37,10,.8)
    for x in (14,W-19):_block(p,edge,x,x+5,-109,5,33,37,1)
    _block(p,M['mat_blue'],W/2-164,W/2+164,-220,258,37,38)
    for u in range(-150,151,25):_block(p,white,W/2+u-.27,W/2+u+.27,-210,27,38,38.12)
    for y in range(-203,27,25):_block(p,white,W/2-153,W/2+153,y,y+.48,38,38.12)
    for y,z,r in [(86,45,5),(95,98,7),(124,117,5)]:_shaft(p,alu,(70,y,z),(W-66,y,z),r,20)
    for x in (W/2-158,W/2+158,*range(W//2-80,W//2+81,40)):
        _shaft(p,rub if abs(x-W/2)>100 else white,(x-4,86,45),(x+4,86,45),7,12)
    x=W/2-(66 if third else 20)
    _deck(p,white,x-44,x+44,70,129,62,128,12,3)
    _deck(p,white,x-40,x+40,43,108,112,134,11,2)
    _mark(p,dark,'cricut maker 3' if third else 'cricut',x,42.8,123,9 if third else 11)
    if third:_shaft(p,M['gold'],(x+18,57,134),(x+18,57,138),8,16)
    for i,X in enumerate((x-18,x+18)):
        _shaft(p,alu,(X,57,48),(X,57,123),9,18)
        _ring_z(p,white,X,57,74,109,9.1,16,20)
        _block(p,white,X-12,X+12,36,47,75,103,2)
        _mark(p,dark,'AB'[i],X,35.8,88,10)
        _shaft(p,edge,(X,57,40),(X,57,48),4)
    return _move_part(p,0 if third else 8,0 if third else .5)