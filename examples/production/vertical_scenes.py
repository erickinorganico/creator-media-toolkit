"""Deterministic vertical scenes. Coordinates use a 480-wide design space."""
from pathlib import Path
import math
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools' / 'stickman-rig'))
from stickman_rig import two_bone


def ease(x):
    return 1 - (1 - max(0, min(1, x))) ** 2.2


def label(d, xy, text, size=20, color='#f5efdb'):
    try:
        font=ImageFont.truetype('arial.ttf',size)
    except OSError:
        font=ImageFont.load_default(size=size)
    x,y=xy;line=''
    for word in text.split():
        trial=(line+' '+word).strip()
        if line and d.textlength(trial,font=font)>480-x-40:
            d.text((x,y),line,font=font,fill=color);y+=size+5;line=word
        else:line=trial
    d.text((x,y),line,font=font,fill=color)


def arm(d, root, target, color, side=1):
    elbow, hand, ratio = two_bone(root, target, 20, 20, side)
    d.line([root, elbow, hand], fill=color, width=5)


def person(d, x, y, t, reach=False, color='#ffbd82'):
    d.ellipse((x-15,y-57,x+15,y-27), fill=color)
    d.line((x,y-27,x,y+16), fill=color,width=5)
    arm(d,(x,y-20),(x+30,y-35 if reach else y+2),color)
    arm(d,(x,y-20),(x-16,y+10),color,-1)
    d.line((x-16,y+39,x,y+16,x+18,y+39),fill=color,width=5)
    d.ellipse((x+4,y-48,x+7,y-45),fill='#172335')


def clock(d):
    d.ellipse((178,251,302,375),fill='#f2e7cd')
    d.line((240,312,240,268),fill='#172335',width=6)
    d.line((240,312,240,280),fill='#e28a69',width=5)


def essay(d, t, beat, local, project):
    d.rounded_rectangle((50,160,430,482),radius=20,fill='#e5dbc8')
    d.rectangle((60,275,420,400),fill='#243344')
    for x in range(74,400,45): d.rectangle((x,348,x+20,352),fill='#b5bdc2')
    # Fixed anchor: this band never moves between the parking and loading shots.
    d.line((60,275,420,275),fill='#ea9d57',width=6)
    if beat==0:
        d.line((70,246,70+330*ease(local/1.1),246),fill='#326c63',width=4)
        if local>=.8: label(d,(185,200),'CURB',24,'#243344')
        if 2.4<=local<2.9: d.rectangle((64,283,416,398),outline='#ea9d57',width=3)
    elif beat in (1,2):
        x=75+105*ease(local/.9)
        if beat==2 and local>=2.8: x=75+105*ease((local-2.8)/.8)
        d.rounded_rectangle((x,298,x+105,337),radius=8,fill='#edbd64' if beat==1 else '#82c8ad')
        d.rectangle((x+24,303,x+56,328),fill='#243344')
        if beat==2 and local>=1.2: d.line((x+82,300,x+82,335),fill='#243344',width=3)
        if local>=1.6: label(d,(155,425),'1 car' if beat==1 else 'A, then B',24,'#243344')
        if beat==1 and local>=3.2: d.rectangle((75,360,405,388),fill='#526170')
    else:
        d.rectangle((65,348,415,368),fill='#667486')
        p=ease(local/2.2)
        d.rectangle((65,348,65+175*min(1,p*2),368),fill='#edbd64')
        if p>.5:d.rectangle((240,348,240+175*(p*2-1),368),fill='#326c63')
        if local>=2:
            label(d,(65,420),'DAY',20,'#243344'); label(d,(290,420),'EVENING',20,'#243344')
    headline=project['beats'][beat]['headline']
    # Two lines, above platform UI safe area.
    words=headline.split(); split=max(1,len(words)//2)
    label(d,(50,505),' '.join(words[:split]),23)
    label(d,(50,535),' '.join(words[split:]),23,'#ffbe7d')


def what_if(d,t,beat,local,project):
    d.rounded_rectangle((35,230,445,488),radius=24,fill='#223759')
    # Independent background layers, deterministic at any seek time.
    d.rectangle((60,260,120,350),fill='#385574')
    d.line((80+math.sin(t*.6)*3,260,80+math.sin(t*.6)*3,350),fill='#82a1b4',width=5)
    for k in range(6):
        x=65+(k*57+t*(3+k))%350; y=280+25*math.sin(t*.3+k)
        d.ellipse((x,y,x+2,y+2),fill='#889db6')
    d.ellipse((360+math.sin(t)*12,275,370+math.sin(t)*12,281),fill='#c7c6b8')
    d.line((240,230,240,250),fill='#73859b',width=2)
    d.ellipse((230,246,250,252),fill='#e1c36b' if int(t*7)%23 else '#a79964')
    d.line((52,443,430,443),fill='#6880a1',width=3)
    if beat==0 or t>=project['duration']-.4:
        clock(d); return
    p=ease((local-.25)/1.2)
    approach=65*ease((local-1.8)/2) if beat==3 else 0
    leave=32*ease((local-4.8)/1.4) if beat==3 else 0
    # Written walking contacts, followed by a stable reaction hold.
    walking=beat==3 and (1.8<local<3.8 or 4.8<local<6.2)
    step=abs(math.sin(local*math.pi*2))*3 if walking else 0
    person(d,125+approach+leave,404-step,t,(beat==1 and local<1.4) or (beat==2 and 1.9<local<2.8))
    person(d,355-approach+leave,404-step,t,beat==3 and .25<local<.8,'#b1dfd3')
    if beat==1:
        d.ellipse((215,256,265,306),fill='#f0b65f')
        shadow=1-ease(local/3.2)
        d.line((125,444,125+60*shadow,444),fill='#111d32',width=8)
        if local<1.8: label(d,(185,380),'Hello?',18)
        else: label(d,(170,370),'No response.',18)
    elif beat==2:
        x=75+150*p
        d.ellipse((x,254,x+122,319),fill='#7994b7')
        d.ellipse((x+60,244,x+165,310),fill='#7994b7')
    else:
        d.polygon(((218,328),(226,282),(254,282),(263,328)),fill='#f0b65f')
        if local>=.8: d.arc((199,266,281,340),195,345,fill='white',width=3)


def pip(d,x,y,t,pose,speaking,back=False,scale=1):
    r=40*scale
    d.polygon([(x-r*1.4,y+100*scale),(x-r,y+40*scale),(x+r,y+40*scale),(x+r*1.4,y+100*scale)],fill='#dc7753')
    d.ellipse((x-r,y-r,x+r,y+r),fill='#f0be8a' if not back else '#694a3a')
    d.polygon([(x-r,y-15*scale),(x-r*.7,y-r*1.2),(x,y-r*.8),(x+r*.5,y-r*1.15),(x+r,y-15*scale)],fill='#694a3a')
    if back:return
    blink=t%4.3<.14 or pose=='proud'
    look=math.sin(t*8)*3 if pose=='worry' else 0
    for dx in [-14,14]:
        if blink:d.line((x+dx*scale-5,y,x+dx*scale+5,y),fill='#28353e',width=3)
        else:d.ellipse((x+(dx-3+look)*scale,y-3*scale,x+(dx+3+look)*scale,y+4*scale),fill='#28353e')
    if speaking:d.ellipse((x-7*scale,y+14*scale,x+7*scale,y+26*scale),fill='#633a37')
    else:d.arc((x-10*scale,y+9*scale,x+10*scale,y+25*scale),0,180,fill='#633a37',width=2)
    if pose in ('point','idea'):
        d.line((x+r,y+60*scale,x+r*1.6,y+10*scale),fill='#f0be8a',width=max(1,int(9*scale)))
    if pose=='worry':d.ellipse((x+r,y+5,x+r+6,y+15),fill='#68c1dc')


def rover(image,t):
    x,y,angle=294,424,0
    if 2.98<=t<4.4:
        u=(t-2.98)/1.42; x=294-100*ease(u/.4) if u<.4 else 194+100*ease((u-.4)/.6)
    elif 4.4<=t<5.4:angle=180*ease((t-4.4)/.7)
    elif 5.4<=t<14.6:angle=180
    elif 14.6<=t<15.28:x=85
    elif t>=15.28:
        p=max(0,min(1,(t-15.28)/1.12));x=85+267*p;y=424-106*p
    sprite=Image.new('RGBA',(75,65));d=ImageDraw.Draw(sprite)
    d.rounded_rectangle((5,10,60,42),radius=8,fill='#3d5a9a')
    for wx in (16,48):d.ellipse((wx-9,34,wx+9,52),fill='#26344c')
    for ex in (40,52):d.ellipse((ex,18,ex+4,23),fill='#ffcf73')
    sprite=sprite.rotate(-angle,resample=Image.Resampling.BICUBIC,expand=True)
    image.paste(sprite,(int(x-sprite.width/2),int(y-sprite.height/2)),sprite)


def cartoon(image,t,project,line,words):
    d=ImageDraw.Draw(image)
    shot=next(s for s in project['shots'] if s['t0']<=t<s['t1'])
    kind=shot['kind']; pose=shot.get('pip','proud')
    if kind=='crayon':
        d.rectangle((0,0,480,854),fill='#c7ad81')
        for k,(start,points) in enumerate([(11.4,[(80,330),(340,330),(340,160)]),(12,[(365,330),(365,160)]),(12.5,[(80,650),(340,480),(340,650)]),(13.1,[(365,650),(365,480)])]):
            u=max(0,min(1,(t-start)/.45)); end=(points[0][0]+(points[1][0]-points[0][0])*u,points[0][1]+(points[1][1]-points[0][1])*u)
            d.line([points[0],end],fill='#354e4b',width=4)
            if u==1:d.line(points,fill='#354e4b',width=4)
        label(d,(80,100),'TALL CLIMB',25,'#354e4b');label(d,(80,700),'SAME HEIGHT',25,'#354e4b');return
    d.rounded_rectangle((35,230,445,491),radius=22,fill='#f1e5ba')
    d.rectangle((324,340,430,446),fill='#527c70');d.line((54,446,430,446),fill='#52605c',width=4)
    if t>=4.4:d.line((265,447,293,452,310,448),fill='#9a683e',width=5)
    if t>=13.6:
        p=ease((t-13.6)/.6);dx=-250*(1-p)
        d.polygon(((88+dx,446),(324+dx,340),(324+dx,446)),fill='#e39261')
    rover(image,t)
    speaking=bool(line and any(w['start']<=t<w['start']+(w['end']-w['start'])*.6 for w in words))
    if kind in ('single','punch'):
        d.rectangle((0,150,480,610),fill='#223759')
        scale=1.65 if kind=='single' else 1.65+.35*ease((t-18.2)/.12)
        pip(d,240,325,t,pose,speaking,scale=scale)
        if pose=='idea':label(d,(300,210),' /',40)
    elif kind=='reverse':pip(d,75,545,t,pose,False,back=True,scale=2.4)
    elif kind!='detail':pip(d,130,265,t,pose,speaking,scale=.85)
    if kind=='detail':
        crop=image.crop((140,250,430,485)).resize((420,340),Image.Resampling.LANCZOS)
        image.paste(crop,(30,220))


def draw(project,t,caption='',line=None,words=(),draft=False):
    if project['format']=='what-if' and t>=project['duration']-.4:
        # The opening clock and its caption return pixel-for-pixel for the loop.
        t=0;caption=' '.join(project['lines'][0]['text'].split()[:3])
    starts=[b['t'] for b in project['beats']]
    beat=max(i for i,s in enumerate(starts) if s<=t); local=t-starts[beat]
    image=Image.new('RGB',(480,854),'#132238');d=ImageDraw.Draw(image)
    title=project['title']
    # Title kept compact so long titles never run into the frame boundary.
    label(d,(50,80),title,28)
    if project['format']=='essay':essay(d,t,beat,local,project)
    elif project['format']=='what-if':what_if(d,t,beat,local,project)
    else:cartoon(image,t,project,line,words)
    d=ImageDraw.Draw(image)
    label(d,(50,580),caption,23,'#ffbe7d')
    if project['format']=='what-if':
        if beat==2:
            z=1+.06*ease(local/.8);w,h=int(480/z),int(854/z)
            image=image.crop(((480-w)//2,(854-h)//2,(480+w)//2,(854+h)//2)).resize((480,854),Image.Resampling.LANCZOS)
        elif beat==3:
            # Small motivated move towards the shared bell, then a reaction hold.
            shift=round(5*ease(local/.8))
            image=image.transform(image.size,Image.Transform.AFFINE,(1,0,shift,0,1,0),fillcolor='#132238')
    return image if draft else image.resize((1080,1920),Image.Resampling.LANCZOS)
