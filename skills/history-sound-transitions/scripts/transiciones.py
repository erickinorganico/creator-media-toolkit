"""Transiciones con causa material para piezas Pillow del canal de historia (extraídas de Madero R1, obra/escenas.py).
Cada una recibe old/new RGBA del MISMO tamaño y p en 0..1; deterministas (semilla).
  tear  papel rasgado (salto de tiempo/lugar)       -> cue 'papel' en t0
  push  la hoja sube (consecuencia: «así que…»)     -> 'paper-swish'
  page  pasa la página (mismo documento sigue)      -> 'paper-swish'
  ink   mancha de tinta desde (cx,cy) (pluma/espíritu)-> lapiz o silencio
  bars  barrotes caen y corta (encarcelamiento)     -> mallet grave + hit
Prueba: python transiciones.py --demo <out.jpg>  (tira 5 tipos x 5 instantes)
"""
import math,random,sys
from PIL import Image,ImageDraw,ImageFilter
INK=(36,61,60);WHITE=(250,242,226)
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def _edge(seed,W,H,x0):
 r=random.Random(seed);n=48;return [(x0+i*H/n*.08+r.uniform(-18,18),i*H/n) for i in range(n+1)]
def tear(old,new,p,seed=1):
 W,H=old.size;x0=W+120-(W+280)*ease(p);e=_edge(seed,W,H,x0);m=Image.new('L',(W,H),0)
 ImageDraw.Draw(m).polygon(e+[(W+400,H+10),(W+400,-10)],fill=255);out=old.copy();out.paste(new,(0,0),m);d=ImageDraw.Draw(out)
 d.line(e,fill=WHITE,width=8);d.line([(x-8,y) for x,y in e],fill=INK,width=2);return out
def push(old,new,p):
 W,H=old.size;k=ease(p);out=Image.new('RGBA',(W,H));out.paste(old,(0,round(-H*k)));out.paste(new,(0,round(H*(1-k))));ImageDraw.Draw(out).line((0,H*(1-k),W,H*(1-k)),fill=INK,width=4);return out
def page(old,new,p):
 W,H=old.size;k=ease(p);x=round(W*(1-k));out=old.copy()
 if x<W:out.paste(new.crop((0,0,W-x,H)),(x,0))
 sh=Image.new('RGBA',(60,H),(*INK,90)).filter(ImageFilter.GaussianBlur(14));out.alpha_composite(sh,(max(0,x-50),0));return out
def ink(old,new,p,cx=None,cy=None,seed=1):
 W,H=old.size;cx=W/2 if cx is None else cx;cy=H*.6 if cy is None else cy;r=ease(p)*1.4*max(W,H);m=Image.new('L',(W,H),0)
 pts=[(cx+r*(1+.12*math.sin(a*5+seed)+.06*math.sin(a*11))*math.cos(a),cy+r*(1+.12*math.sin(a*5+seed))*math.sin(a)) for a in [i/90*math.tau for i in range(90)]]
 ImageDraw.Draw(m).polygon(pts,fill=255);ring=Image.new('RGBA',(W,H),(*INK,0));ring.putalpha(m.filter(ImageFilter.MaxFilter(31)))
 out=old.copy();out.alpha_composite(ring);out.paste(new,(0,0),m);return out
def bars(old,new,p,n=6):
 if p>=.8:return new
 W,H=old.size;out=old.copy();d=ImageDraw.Draw(out);yy=-H+H*ease(p*1.25)
 for i in range(n):x=(i+.5)*W/n;d.rectangle((x-16,yy,x+16,yy+H),fill=(52,54,54),outline=INK,width=3)
 for y in (yy+H*.18,yy+H*.82):d.rectangle((0,y-14,W,y+14),fill=(52,54,54),outline=INK,width=3)
 return out
if __name__=='__main__' and '--demo' in sys.argv:
 W,H=270,480;a=Image.new('RGBA',(W,H),(196,170,128,255));b=Image.new('RGBA',(W,H),(28,52,56,255))
 ImageDraw.Draw(a).text((20,20),'A',fill=INK);ImageDraw.Draw(b).text((20,20),'B',fill=WHITE)
 fns=[tear,push,page,ink,bars];ps=[.1,.3,.5,.7,.9];sheet=Image.new('RGB',(W*5,H*5))
 for r,f in enumerate(fns):
  for c,p in enumerate(ps):sheet.paste(f(a,b,p).convert('RGB'),(c*W,r*H))
 sheet.save(sys.argv[sys.argv.index('--demo')+1],quality=85);print('ok',[f.__name__ for f in fns])
