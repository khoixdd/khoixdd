"""Draw the Sài Gòn skyline in Vietnam local time."""
from random import Random
from math import sin
from datetime import datetime
from zoneinfo import ZoneInfo

palettes=[
"485886 f7a68e ffe2ae fff4ce b48793 846783 4f496c 232c4c 171d39 edc389 c29861 795549",
"2074a8 73c9dd fff6cf fffbe4 8dbcc1 518ca5 296688 124263 092d48 d2dd72 8ebc56 457f47",
"343066 e37875 ffd187 fff7c5 cd7372 905272 523961 292345 131932 f1ae53 cf703a 7e393a",
"06102c 223f7c 827bb8 e3f9ff 52558e 303f73 182d56 101a3b 070f27 61959b 306478 153652"]


def phase(h):
    return 0 if 5<=h<8 else 1 if 8<=h<17 else 2 if 17<=h<19 else 3

def draw(t):
    rng=Random(132)
    R=rng.randint
    U=rng.uniform
    sky,mid,horizon,sun,far,back,front,dark,ink,*_=['#'+i for i in palettes[t].split()]
    light='#ffdc8a' if t>=2 else sun
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="236" viewBox="0 0 1080 236"><title>Khoi Dang · Sài Gòn</title>']
    a=s.append
    def rect(x,y,w,h,c,o=1):a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" opacity="{o}"/>')
    def p(d,c,o=1):a(f'<path d="{d}" fill="{c}" opacity="{o}"/>')
    def l(d,c,w=1,o=1):a(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>')
    def dot(x,y,r,c,o=1):a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{o}"/>')
    a(f'''<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset=".68" stop-color="{mid}"/><stop offset="1" stop-color="{horizon}"/></linearGradient>
    <radialGradient id="halo"><stop stop-color="{sun}" stop-opacity=".66"/><stop offset="1" stop-color="{sun}" stop-opacity="0"/></radialGradient>
    <linearGradient id="shade"><stop stop-color="{ink}" stop-opacity=".94"/><stop offset=".22" stop-color="{ink}" stop-opacity=".79"/><stop offset=".55" stop-color="{ink}" stop-opacity="0"/></linearGradient>
    <linearGradient id="river" x2="0" y2="1"><stop stop-color="{back}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
    <clipPath id="cut"><rect width="1080" height="236" rx="14"/></clipPath></defs><g clip-path="url(#cut)">''')
    rect(0,0,1080,180,'url(#sky)')
    if t==3:
        for i in range(111):dot(R(12,1078),R(1,109),R(3,10)/10,sun,R(3,9)/10)
    rng.seed(34)
    x=[513,643,632,576][t]; y=[115,48,109,54][t]
    dot(x,y,[171,123,158,94][t],'url(#halo)')
    dot(x,y,[29,21,34,17][t],sun)
    for i in range(22):
        u,v=R(150,1120),R(26,130)
        a(f'<g transform="translate({u} {v}) scale({U(.3,1.4):.2f})">')
        p('M-95 0Q-34 -3 -19 -5Q-7 -15 12 -8Q30 -10 40 -4L98 -1Z',sun,.07 if t==3 else .19)
        a('</g>')
    for u,v,z in [(448,65,1),(478,53,.76),(470,76,.48),(503,68,.42),(425,83,.6)]:
        a(f'<g transform="translate({u} {v}) scale({z})">')
        p('M-10 -4Q-3 -3 0 1Q5 -5 12 -5Q5 -3 0 4Q-3 0 -10 -4',dark,.83)
        a('</g>')
    def tower(x,b,w,h,c,detail=False):
        y=b-h
        rect(x,y,w,h,c)
        rect(x,y,w//4,h,horizon,.18)
        rect(x+w-3,y,3,h,ink,.22)
        rect(x+3,y-3,w//2,3,c)
        if detail:
            for i in range(5,w-3,5):
                for j in range(3,h-1,5):
                    if R(0,3)==0:rect(x+i,y+j,2,1.6,light if R(0,3)==0 else mid,.77 if t>=2 else .42)
    for layer,c in enumerate([far,back,front]):
        u=0
        while u<1080:
            w=R(10,34)
            h=R(14,49)+int(38*abs(sin(u/80)))-10*layer
            if 530<u<680:h=h//2
            tower(u,177,w,max(9,h),c,layer==2)
            u+=w+R(0,4)
    # Bitexco tower and helipad
    p('M713 167 Q716 111 707 73 Q715 64 735 68 Q749 95 741 167Z',dark)
    p('M713 167 Q717 111 707 73 L717 71 L724 167Z',back)
    for j in range(16):l(f'M718 {75+j*4}l20 -3',light,.65,.38)
    p('M730 91l28 -5 -6 6 -21 2',ink)
    l('M728 91l30 -5',light,1.2)
    # Stepped Landmark 81
    for u,v,w in [(857,81,13),(866,55,12),(876,34,9),(884,51,9),(892,73,8),(899,97,7),(849,106,10)]:
        rect(u,v,w,169-v,dark)
        rect(u,v,2,169-v,mid,.64)
        for j in range(v+3,161,4):rect(u+3,j,w-4,1,light if R(0,6)==0 else back,.76)
    l('M880 35V13',dark,1.6);dot(880,13,1,light)
    for u in [400,475,526,666,692,746,782,808,923,948,977,1034,1062]:
        tower(u,176,R(18,33),R(39,82),dark,True)
    for u in range(310,1080,12):tower(u,179,13,R(7,27),ink,True)
    # Cable-stayed bridge
    for i in range(1,14):
        l(f'M{547+i} {67+i*4}L{555+i*13} 169',sun,.72,.75)
        l(f'M{547+i} {67+i*4}L{555-i*10} 169',sun,.72,.7)
    p('M544 62 Q581 100 566 179H554Q571 114 544 62',ink)
    l('M544 62 Q581 100 566 179',sun,1.5)
    l('M0 175H310 Q559 159 804 175',ink,6)
    l('M0 172H310 Q559 156 804 172',light,1.4)
    rect(0,178,1080,58,'url(#river)')
    for u in range(0,1080,4):
        c=rng.choice([ink,ink,back,front,mid])
        rect(u,178,4,R(10,60),c,.42)
    for u in [505,563,629,692,724,771,833,879,898,971,1024]:
        dot(u,175,1.6,light)
        for i in range(35):
            k=R(0,55)
            rect(u+R(-7,6)-4,180+k,R(2,14),1,light,round(.72-k/85,2))
    for i in range(345):rect(R(310,1080),R(182,236),R(5,37),1,rng.choice([sky,mid,ink]),.36)
    p('M640 209H725L713 215H653Z M654 208L666 200H698L704 208Z',ink)
    rect(665,203,32,3,light)
    l('M612 215h101',mid,1)
    rect(0,0,1080,236,'url(#shade)')
    a('''<g font-family="Inter Variable,Arial,sans-serif" fill="#fff">
<text x="58" y="119" font-weight="650" font-size="56" letter-spacing="-2.4">Khoi Dang</text>
<text x="61" y="157" font-size="16" font-weight="500" letter-spacing="3.5">COMPUTER SCIENCE</text>
</g></g></svg>''')
    return '\n'.join(s)

if __name__ == "__main__":
    hour = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).hour
    print(draw(phase(hour)))
