"""Motion assemblies for the enclosed printers and the laser bench. Dimensions in mm.
All housings are open shells. Reuses the host's mesh and material batching by material.
"""
from typing import TYPE_CHECKING
from math import pi,cos,sin
if TYPE_CHECKING:
    from build_machines import mat, M, Part, _port, _tube, spool_part, _acrylic, _cone
    from fleet_form import _block,_deck,_profile,_panel,_ring_z,_shaft,_mark,_move_part,_wire,_v,_bank
    from machine_shells import _skin, _rr


def _pane(name,color,transmission=.97):
    m=mat(name,color,.075)
    s=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    s.inputs['Transmission Weight'].default_value=transmission
    s.inputs['IOR'].default_value=1.47
    s.inputs['Alpha'].default_value=1
    _window_mix(m,{'Aura_Amber':.44,'ProHD_View':.25,'CR200_Window':.28,'P2S_Window':.29,'AMS_Cover':.25}[name])
    # Tint the straight-through path as well. Two surfaces, so each contributes part of the density.
    if name in ('ProHD_View','Aura_Amber'):
        tr=next(k for k in m.node_tree.nodes if k.type=='BSDF_TRANSPARENT')
        tr.inputs[0].default_value=(.598,.598,.61,1) if name=='ProHD_View' else (1,.76,.44,1)
    return m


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


def _frame(p,m,x,X,y,Y,z,Z,wall,r):
    def loop(t,h):
        return [(u,v,h*.001) for u,v in _rr((x+t)*.001,(X-t)*.001,(y+t)*.001,(Y-t)*.001,max(6,r-t*.52)*.001)]
    _skin(p,m,[loop(0,z),loop(0,Z-1),loop(1,Z),loop(wall,Z),loop(wall,z)],closed=True)


def _fan(p,x,y,z,r):
    _shaft(p,M['rubber'],(x,y-1,z),(x,y+1,z),r,20)
    _shaft(p,M['dark'],(x,y-3,z),(x,y-1,z),r*.32,12)
    for i in range(7):
        a=i*pi*2/7
        _shaft(p,M['dark'],(x+r*.28*cos(a),y-1.5,z+r*.28*sin(a)),
               (x+r*.83*cos(a+.42),y-1.5,z+r*.83*sin(a+.42)),r*.112,6)


def _chamber(p,W,D,H,side,cr):
    rail,black,rubber,white=[M[m] for m in ('chrome','black','rubber','white')]
    base=100 if cr else 46;roof=H-(33 if cr else 47);C=W/2
    glass=_pane('CR200_Window' if cr else 'P2S_Window','#E6EBED' if cr else '#CBD5D9')
    for x in (32,W-32):
        for y in (38,D-38):_shaft(p,rubber,(x,y,0),(x,y,10),14)
    _deck(p,side,0,W,12,D,10,base,16,3)
    _frame(p,side,0,W,12,D,roof,H,28,17)
    _block(p,black,19,W-19,D-18,D,base,roof)
    for x in (0,W-22):
        for y in (12,D-36):_block(p,side,x,x+22,y,y+36,base-1,roof+1,3)
        _block(p,glass if cr else side,x+6,x+13,48,D-36,base,roof)
        if cr:
            for z in (base,roof-13):_block(p,black,x+4,x+17,47,D-35,z,z+13)
    if cr:
        # Dark radiused moulding, with a real clear central aperture and a return inside the door.
        def bezel(x,z,X,Z,r,y):
            return [_v((u,y,v)) for u,v in _rr(x,X,z,Z,r)]
        _skin(p,side,[bezel(0,10,W,H,33,20),bezel(0,10,W,H,33,5),bezel(3,13,W-3,H-3,30,0),
                      bezel(23,base,W-23,roof,25,0),bezel(27,base+4,W-27,roof-4,21,3),
                      bezel(27,base+4,W-27,roof-4,21,20)],closed=True)
        _skin(p,glass,[bezel(25,base+2,W-25,roof-2,23,y) for y in (4,7)])
        # Dot-printed perimeter on the inside edge of the clear front door.
        dots=p.bm(black)
        def dot(x,z):
            dots.faces.new([dots.verts.new(_v((x+1.15*cos(j*pi/4),3.92,z+1.15*sin(j*pi/4)))) for j in range(8)])
        for x in range(46,W-40,8):
            for z in (base+7,roof-7):dot(x,z)
        for x in (30,W-30):
            for z in range(base+22,roof-17,8):dot(x,z)
        _skin(p,black,[bezel(9,17,W-9,H-8,25,-.5),bezel(10,18,W-10,H-9,24,-.5),
                       bezel(10,18,W-10,H-9,24,.3),bezel(9,17,W-9,H-8,25,.3)],closed=True)
    else:
        fascia=mat('P2S_Trim','#9C9C9B',.38,metal=.16)
        for x in (0,W-24):
            _block(p,black,x,x+24,0,20,base,roof,2)
            _block(p,fascia,x if not x else W-8,8 if not x else W,-.24,12.5,base,roof,1.9)
        _block(p,black,0,W,0,18,10,base,3)
        _block(p,fascia,137,W,0,18,roof,H,3)
        _block(p,black,0,137,23,32,roof-20,H,2)
        _block(p,glass,24,W-24,4,7,base,roof)
    for z in (base+18,roof-44):_block(p,black,14,33,0,15,z,z+26,2)
    if cr:
        _block(p,black,W-25,W-18,-1,9,base+66,roof-40,1.6)
        # Both flanks have a dark inset and two banks of small round vents.
        for xx in (4,W-17):
            _profile(p,black,xx,xx+13,[(48,base),(48,base+70),(D-122,base+70),
                                      (D-122,roof-3),(D-34,roof-3),(D-34,base)],4)
            face=xx if xx<50 else xx+13
            for col in range(5):
                y=D-110+col*15
                for z in range(base+19,roof-12,17):
                    _shaft(p,M['dark'],(face-.45,y,z),(face+.45,y,z),3.7,8)
    else:
        mid=base+.55*(roof-base)
        _block(p,black,W-61,W-21,.5,8,mid-11,mid+11,3)
        _skin(p,rail,[[_v((x,y,z)) for x,z in _rr(W-65,W-16,mid-7,mid+7,6)] for y in (-3.5,3)])
        _mark(p,black,'Bambu Lab',W-40,-3.7,mid,6)
    # Moving bed, support arms, guide rods, belt edges and carriage. Parked clear of plate.
    L=200 if cr else 256;Y=D*.50;Z=base+61;gy=D*.48;gz=roof-57;X=C-31 if cr else C+30
    for x in (C-L*.38,C+L*.38):
        _shaft(p,rail,(x,D-41,base),(x,D-41,roof),5,12)
        _block(p,black,x-11,x+11,D-54,D-28,Z-33,Z+10,2)
        _block(p,M['dark'],x-9,x+9,Y-70,D-41,Z-20,Z-10)
    _shaft(p,rail,(C,D-36,base),(C,D-36,roof),4,12)
    _deck(p,black,C-L/2-7,C+L/2+7,Y-L/2-7,Y+L/2+7,Z-11,Z,7,1)
    _deck(p,M['grey'] if cr else M['gold'],C-L/2,C+L/2,Y-L/2,Y+L/2,Z,Z+2,4,.4)
    for x in (32,W-32):
        _shaft(p,rail,(x,18,gz),(x,D-16,gz),5)
        _block(p,black,x-10,x+10,gy-21,gy+21,gz-16,gz+16,2)
        _block(p,white,x-4,x+4,25,D-22,roof-7,roof)
    for z in (gz-9,gz+9):_shaft(p,rail,(32,gy,z),(W-32,gy,z),5,16)
    _block(p,rubber,32,W-32,gy+5,gy+9,gz-3,gz+3)
    _block(p,black,X-31,X+31,gy-39,gy+12,gz-29,gz+33,4)
    _block(p,white,X-29,X+29,gy-42,gy-38,gz-24,gz+28,1.2)
    _fan(p,X,gy-42,gz,19)
    _shaft(p,rail,(X,gy-17,gz-37),(X,gy-17,gz-27),7)
    _cone(p,M['brass'],_v((X,gy-17,gz-45)),_v((X,gy-17,gz-37)),.0007,.005)
    _wire(p,black if cr else white,[(X,gy-18,gz+30),(X,gy,gz+53),
          (X+31,gy+54,482 if cr else H-15),(W-57,D-21,H-20)],3 if cr else 2.6,15)
    _fan(p,W-84,D-19,roof-62,34)
    for j in range(9):_block(p,M['dark'],48+j*10,52+j*10,D-19,D-16,base+27,base+88)
    if cr:
        for z in (136,310):_shaft(p,black,(-2.5,18,z),(7,18,z),8)
        X=W-91
        _mark(p,white,'CREALITY',76,-.4,53,15)
        _block(p,rubber,X-53,X+53,-2,1,22,90,2)
        _block(p,black,X-48,X+48,-2.3,-1.8,26,86)
        _mark(p,white,'CREALITY',X,-2.55,80,8)
        for x1,x2,z1,z2 in ((-44,10,53,73),(-44,-18,30,50),(-16,10,30,50)):
            _block(p,M['dark'],X+x1,X+x2,-2.6,-2.2,z1,z2)
        for i in range(3):
            _block(p,M['grey'],X+16,X+42,-2.65,-2.3,34+i*15,36+i*15)
        _mark(p,white,'i',X-3,-2.8,40,10)
        _socket(p,white,X-3,40,[(-2.85,5.6),(-2.85,6),(-2.45,6),(-2.45,5.6)],14)
        _socket(p,white,X-31,40,[(-2.85,3),(-2.85,5),(-2.45,5),(-2.45,3)],12)
        for side_x in (3,W-4):
            _skin(p,black,[[_v((side_x+dx,y,z)) for y,z in _rr(45+b,D-117-b,base+67+b,roof-9-b,22-b)]
                         for dx,b in ((0,0),(1,0),(1,7),(0,7))],closed=True)
        _frame(p,black,19,W-19,32,D-21,H,H+5,12,16)
        # Hollow, shouldered polycarbonate hood, seated on the collar.
        loops=[]
        for t,z in ((0,H+4),(0,H+19),(21,497),(27,503),(27,500),(23,496),(3,H+18),(3,H+4)):
            loops.append([(x,y,z*.001) for x,y in _rr((25+t)/1000,(W-25-t)/1000,(38+t)/1000,(D-32-t)/1000,.017)])
        _skin(p,glass,loops,closed=True)
        _deck(p,glass,52,W-52,65,D-59,500,503,16,.6)
        _shaft(p,black,(W-12,D*.75,300),(W+30,D*.75,300),8)
    else:
        _panel(p,76,10.45,H-35,119,68,70,rubber,mat('P2S_Display','#313131',.18),white)
        _block(p,black,32,125,10,24,H-39,H-22)
        _mark(p,black,'P2S',W-41,-.35,H-25,14)
        # The glass is recessed into the top rim; it is also the AMS support plane.
        _deck(p,glass,28,W-28,40,D-28,H-4,H,12,.8)
        _frame(p,black,24,W-24,36,D-24,H-7,H-4,9,13)
        letters=p.bm(black);start=len(letters.verts)
        _mark(p,black,'Bambu Lab',0,0,0,17)
        for v in list(letters.verts)[start:]:v.co=_v((W-5.76,D*.5+1000*v.co.x,205+1000*v.co.z))


def creality_cr200b():
    p=Part();_chamber(p,411,435,405,mat('CR200_Frame','#252527',.32,coat=.14),True);return p


def bambu(ams=False):
    p=Part();_chamber(p,392,406,478,mat('P2S_Panels','#727271',.38),False)
    if ams:
        ams_2_pro(p,10,63,478)
        # Rear-facing delivery tube and guide, confined to the existing cabinet depth.
        _wire(p,M['white'],[(181,342,518),(181,366,519),(221,391,509),(281,393,483),(302,390,477)],2.7)
        _block(p,M['black'],172,191,342,351,510,527,3)
    return p


def ams_2_pro(p,x,y,z):
    body=mat('AMS_Grey','#2B2D30',.43);lid=_pane('AMS_Cover','#CFD5DC')
    _deck(p,body,x,x+372,y,y+280,z,z+14,16,3)
    _frame(p,body,x,x+372,y,y+280,z+14,z+84,10,18)
    # Transparent cover is an arch with end panes rather than a solid tinted roll.
    top=[(y+6,z+84),(y+16,z+145),(y+46,z+200),(y+76,z+222),(y+109,z+226),(y+205,z+226),(y+246,z+210),(y+269,z+172),(y+274,z+84)]
    for u in (x+4,x+365):_profile(p,lid,u,u+3,top)
    _profile(p,lid,x+7,x+365,top+[(v,h-2.4) for v,h in reversed(top)])
    for i,k in enumerate((1,4,2,6)):
        X=x+54+i*88
        spool_part(p,M['spools'][k],X*.001,(y+147)*.001,(z+116)*.001,axis='x',r_out=.1,width=.064)
        # Independent curved modules behind the smoked leading edge of the hood.
        _profile(p,body,X-27,X+27,[(9+y,67+z),(44+y,67+z),(44+y,108+z),
                 (34+y,113+z),(20+y,100+z),(10+y,88+z)],4)
        _shaft(p,M['grey'],(X-17,y+32,z+105),(X+17,y+32,z+105),8,16)
        _shaft(p,M['orange'],(X,y+11,z+97),(X,y+27,z+97),8,16)
        _profile(p,lid,X-19,X+19,[(y+9,z+86),(y+13,z+100),(y+29,z+116),
                 (y+39,z+114),(y+39,z+111),(y+29,z+113),(y+16,z+99),(y+12,z+86)],1)
        _block(p,M['grey'],X-14,X+14,y+33,y+45,z+109,z+118,2)
        _shaft(p,M['white'],(X,y+39,z+117),(X,y+39,z+120),5)
        _wire(p,M['spools'][k],[(X,y+39,z+119),(X,y+41,z+139),(X,y+59,z+164)],1.4)
    _block(p,M['black'],x+13,x+359,y+2,y+12,z+81,z+86)
    _block(p,M['grey'],x+152,x+220,y-2,y+16,z+80,z+91,3)
    _mark(p,M['white'],'AMS 2 Pro',x+309,y-.2,z+43,14)
    for X in (x+26,x+346):_block(p,M['black'],X-10,X+10,y-2,y+10,z+68,z+98,2)


def _laser_well(p,W,D,H,aura):
    shell=M['white'];bed=mat('Glowforge_Liner','#26282B',.55);steel=M['grey'];trim=M['dark'];clear=_pane('Aura_Amber','#EC7438',.89) if aura else _pane('ProHD_View','#85858A')
    t=39 if aura else 54;top=H-12;b=27 if aura else 43.2;d=D-(64 if aura else 96)
    _deck(p,trim,14,W-14,14,D-14,0,13,31,3)
    _deck(p,shell,0,W,0,D,11,b-3,32,4)
    _deck(p,bed,t-14,W-t+14,19,d,b-3,b-1,13,.5)
    for x in range(t+5,W-t,11):_block(p,trim,x,x+2,35,d-5,b-1,b)
    for y in range(41,d-5,18):_block(p,black:=M['black'],t,W-t,y,y+1,b-1,b)
    for x in (0,W-t):
        _deck(p,shell,x,x+t,0,D,b-3,top,18,2)
        _block(p,bed,x+1,x+t-1,32,d,b,top-8)
    # The Pro's front door is narrower than the body. Its radiused return leads into
    # the material path, not a black stripe. Width estimates from the frontal photo;
    # the specified 508 mm is the stock limit, not a measured slot width.
    for y,Y in [(0,22),(d,D)]:
        if aura:
            _block(p,shell,t-6,W-t+6,y,Y,b-3,top,2)
            continue
        def wall(y):return [_v((x,y,z)) for x,z in _rr(t-6,W-t+6,b-3,top,2)]
        def throat(y,w,h):
            return [_v((x,y,z)) for x,z in _rr((W-w)/2,(W+w)/2,b+4.5-h/2,b+4.5+h/2,h/2-.05)]
        lip,back=(y,Y) if not y else (Y,y); inward=1 if not y else -1
        _skin(p,shell,[wall(back),wall(lip),throat(lip,542,14),
                       throat(lip+inward*1.7,538,11),throat(lip+inward*6,520,9),
                       throat(back,520,9)],closed=True)
    _deck(p,shell,0,W,d,D,top,H,21,2)
    border=mat('Glowforge_Rim','#1B2228',.24,coat=.42) if not aura else shell
    inset=84 if aura else 181
    if aura:
        # The coloured rim comes forward to the shell edge. Cut the white surround away at the nose.
        for x in (0,W-inset):_deck(p,shell,x,x+inset,0,d,top,H,19,1.5)
        _deck(p,shell,inset-12,W-inset+12,d-43,d+4,top,H,10,2)
        edge=mat('Aura_Edge','#CE6300',.34,coat=.35)
        _frame(p,edge,84,W-84,0,d-41,top+1,H-.25,18,18)
        _deck(p,clear,102,W-102,17.8,d-58.8,top+5,H-.92,12,.7)
        # Bright central strip and rounded pale badge visible in the plan view.
        # Their depth and seating are estimated. No internal mechanism inferred.
        strip=mat('Aura_Strip','#D6641D',.36,coat=.18);cx=W/2
        _deck(p,strip,cx-26,cx+26,202,d-59,H-.92,H-.34,4,.18)
        _deck(p,shell,cx-26.5,cx+26.5,149,202,H-.92,H,7,.1)
        _mark(p,edge,'glowforge',cx,175,H+.04,9.5,0)
        # Shallow pull bows outwards at the centre; radius rolls over the front moulding.
        lip=[]
        for i in range(29):
            f=2*i/28-1;u=85+(W-170)*i/28;bow=1-f*f
            lip.append([_v((u,y,z)) for y,z in [(4,H-1),(1,H),(-1-bow,H-1),
                   (-1.2-.8*bow,H-5),(-1.2-.8*bow,top-11-14*bow),(-1-bow,top-14-14*bow),
                   (.3,top-14-14*bow),(.3,top+4),(4,H-3)]])
        _skin(p,edge,lip)
    else:
        # A narrow border front and back leaves the two arm positions visible.
        _frame(p,shell,0,W,0,d,top,H-.5,5,39)
        def reveal(x,y,r,z):return [_v((u,v,z)) for u,v in _rr(x,W-x,y,d-y,r)]
        _skin(p,border,[reveal(4,4,35,top),reveal(4,4,35,H-1),reveal(5,5,34,H),
               reveal(inset,26,13,H),reveal(inset,26,13,top)],closed=True)
        _deck(p,clear,inset-1,W-inset+1,25,d-25,top+4,H-1,14,1)
        _block(p,trim,40,W-40,-1,3,top-3,top,1)
        # Fine end grilles sit flush on the shoulders either side of the black lid.
        for x in (14,W-inset+10):
            for y in range(88,390,5):_block(p,trim,x,x+inset-24,y,y+1.3,H-.4,H+.35)
        _frame(p,steel,4,W-4,4,d-3,H-1.5,H+.3,2,32)
        # Small dark square at the left edge of the door, above the slot.
        _block(p,trim,208,226,-.48,.36,60,78,.28)
    for x in (t,W-t-18):_block(p,steel,x,x+18,22,d-13,top-12,top-8,1)
    for x in (W*.19,W*.81):_shaft(p,steel,(x-33,d,H-5),(x+33,d,H-5),5)
    for x in (t+4,W-t-4):_shaft(p,steel,(x,20,top-29),(x,d,top-29),4)
    r=17 if aura else 24;cx=W-42 if aura else W-75
    _ring_z(p,steel,cx,48,H-2,H+.45,r-3,r,28)
    _shaft(p,shell,(cx,48,H-2),(cx,48,H+.42),r-3,28)
    if not aura:
        _mark(p,steel,'glowforge',W-236,-.36,69,15)
        for x in (179.5,W-181.5):_block(p,trim,x,x+2,-.5,.2,b-3,top-4)
    _port(p,(W-(110 if aura else 120))*.001,D*.001,.060 if aura else .080,.05)


def _laser_head(p,w,t,x,y,z):
    steel=mat('Glowforge_Gantry','#C9CCCE',.35,metal=.8);head=mat('Glowforge_Head','#2B2D30',.45)
    _block(p,steel,t,w-t,y-11,y+11,z+4,z+22,2)
    _shaft(p,M['chrome'],(t,y-13,z+14),(w-t,y-13,z+14),3)
    for u in (t,w-t-14):_block(p,head,u,u+14,y-14,y+15,z+6,z+27,1)
    _block(p,M['white'] if w==556 else head,x-30,x+30,y-34,y+9,z-21,z+28,5)
    _shaft(p,steel,(x,y-17,z-33),(x,y-17,z-21),13,16)
    _shaft(p,M['rubber'],(x,y-17,z-34),(x,y-17,z-33),7)
    _mark(p,head if w==556 else M['white'],'G',x,y-15,z+28.3,20,0)


def glowforge_pro(working=False):
    p=Part();_laser_well(p,965,527,210,False)
    # Behind the carriage on each arm. Static job centre Y=316; its rear face ends at 343.
    tube=mat('Glowforge_Tube','#836782',.19,coat=.45)
    y=369 if working else 394
    for x in (76,889):
        _block(p,M['grey'],x-18,x+18,y-39,y+11,147,162,3)
        _shaft(p,M['white'],(x-15,y,169),(x+15,y,169),22,20)
    _shaft(p,tube,(90,y,169),(875,y,169),18,24)
    _shaft(p,M['grey'],(90,y-11,183),(875,y-11,183),1.8,8)
    if not working:_laser_head(p,965,54,125,358,155)
    return p


def glowforge_aura():
    p=Part();_laser_well(p,556,521,127,True);_laser_head(p,556,39,122,357,72)
    return p