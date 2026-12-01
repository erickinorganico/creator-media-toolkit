"""Contrato técnico de escenas.py en muestras pequeñas, ANTES del render completo (sustituye a qa_seek.py).
Nació de defectos reales: caché mutable (Madero R1), bandera de altura negativa y silla invertida en p≈0
(Madero), cuadros casi vacíos a mitad de transición (Madero HOJA-QA-3 120.76/120.85 s, hoja-0 24.2/48.4 s).

Comprueba (exit 1 si falla alguno):
  propiedad   pintar sobre draw(t) no altera el siguiente draw(t)          (caché devuelve copia)
  seek        mismo hash en orden adelante / atrás / intercalado            (estado oculto entre escenas)
  extremos    cada transición en t0, t0+1/fps, mitad, final-1/fps, final, y +1 cuadro tras el corte:
              no lanza excepción y el cuadro no está casi vacío (>= --vacio de teselas planas; tomas 'pale' exentas)
  planos      ninguna toma dura > --max-plano s  (planos<=3 s del canal)
  captions    ningún grupo de cap_words() con > 3 palabras
  benchmark   s/cuadro en frío y estimación del render completo con --workers
Uso: python qa_render_contrato.py --obra <pieza>/obra --out evidence/QA-CONTRATO.json [--max-shots 0] [--fps 12]
Requiere escenas.draw(t,with_captions); usa si existen SHOTS (t0,fn,tipo,...), TD {tipo:dur}, DURATION, cap_words().
Un PASS cubre sólo las muestras listadas; no certifica estética, acting ni sonido.
"""
import sys,json,time,math,hashlib,argparse,importlib
from pathlib import Path
import numpy as np
from PIL import ImageDraw

def h(im):return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()[:16]
def vacio(im,thr):
 """Fracción de teselas planas (std<4) bajo la franja de captions. Calibrado en hojas reales de Madero:
 vacíos 24.2/48.4/120.76 s = .71-.95; planos normales .23-.62."""
 g=np.asarray(im.convert('L').resize((135,240)),'float32')[60:236];b=g.reshape(11,16,9,15).transpose(0,2,1,3).reshape(99,-1)
 f=float((b.std(1)<4).mean());return f>=thr,round(f,2),None

def main(a):
 obra=Path(a.obra).resolve();sys.path.insert(0,str(obra));E=importlib.import_module(a.module)
 fps=a.fps;dur=getattr(E,'DURATION',None);shots=list(getattr(E,'SHOTS',[]));TD=getattr(E,'TD',{})
 fail=[];rep={}
 # benchmark + propiedad
 t=float(a.t);t0=time.perf_counter();f=E.draw(t,True);cold=time.perf_counter()-t0;ref=h(f)
 ImageDraw.Draw(f).rectangle((0,0,f.width,f.height),fill=(255,0,0));t0=time.perf_counter();g=E.draw(t,True);warm=time.perf_counter()-t0
 rep['propiedad']=dict(t=t,igual_tras_pintar=h(g)==ref)
 if h(g)!=ref:fail.append(f'propiedad: pintar sobre draw({t}) cambió el siguiente draw -> la caché entrega el objeto, no una copia')
 # seek
 ts=[float(x) for x in a.times.split(',')] if a.times else [t,(dur or 10)*.5,(dur or 10)*.9]
 fw={x:h(E.draw(x,True)) for x in ts};bw={x:h(E.draw(x,True)) for x in reversed(ts)};mix={}
 for x in ts:E.draw(ts[-1],True);mix[x]=h(E.draw(x,True))
 bad=[x for x in ts if not fw[x]==bw[x]==mix[x]];rep['seek']=dict(times=ts,distintos=bad)
 if bad:fail.append(f'seek: distinto según orden en {bad}')
 # extremos de transición
 ext=[];sel=[(i,s) for i,s in enumerate(shots) if i and TD.get(s[2],0)]
 if a.max_shots:sel=sel[:a.max_shots]
 slow=[]
 for i,s in sel:
  T0=s[0];D=TD[s[2]];fr=1/fps
  for lab,x in (('t0',T0),('t0+1',T0+fr),('mitad',T0+D/2),('fin-1',T0+D-fr),('fin',T0+D),('fin+1',T0+D+fr)):
   try:
    c0=time.perf_counter();im=E.draw(x,True);slow.append(time.perf_counter()-c0);v,fl,_=vacio(im,a.vacio)
    if v and s[2]!='pale' and not(lab=='t0' and shots[i-1][2]=='pale'):fail.append(f'toma {i} {s[2]} {lab} t={x:.3f}: cuadro casi vacío ({fl:.0%} teselas planas)')
    ext.append(dict(toma=i,tipo=s[2],muestra=lab,t=round(x,3),planas=fl))
   except Exception as ex:fail.append(f'toma {i} {s[2]} {lab} t={x:.3f}: excepción {type(ex).__name__}: {ex}')
 rep['extremos']=ext
 # planos y captions
 if shots:
  st=[s[0] for s in shots]+[dur or shots[-1][0]];largos=[(i,round(b-a_,2)) for i,(a_,b) in enumerate(zip(st,st[1:])) if b-a_>a.max_plano]
  rep['planos_largos']=largos
  for i,d in largos:fail.append(f'toma {i} dura {d}s > {a.max_plano}s: añadir beat visual o corte con causa')
 if hasattr(E,'cap_words'):
  big=[(round(x[0],2),' '.join(w for w,_ in x[2])) for x in E.cap_words() if len(x[2])>3]
  rep['captions_largos']=big
  for t_,txt in big:fail.append(f'caption @{t_}s con >3 palabras: «{txt}»')
 per=float(np.median(slow)) if slow else cold;n=math.ceil((dur or 0)*fps)
 rep['benchmark']=dict(frio_s=round(cold,3),cache_s=round(warm,4),mediana_s=round(per,3),cuadros=n,estimado_min=round(n*per/max(1,a.workers)/60,1),workers=a.workers)
 rep['fallos']=fail;rep['pass']=not fail
 rep['fuentes_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(obra.glob('*.py'))}
 txt=json.dumps(rep,ensure_ascii=False,indent=1)
 if a.out:Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(txt,encoding='utf8')
 print(json.dumps({k:rep[k] for k in ('propiedad','seek','benchmark','fallos','pass')},ensure_ascii=False,indent=1))
 return 0 if not fail else 1

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--obra',required=True);ap.add_argument('--module',default='escenas');ap.add_argument('--out')
 ap.add_argument('--t',type=float,default=.4);ap.add_argument('--times');ap.add_argument('--fps',type=int,default=12);ap.add_argument('--max-shots',type=int,default=0)
 ap.add_argument('--max-plano',type=float,default=3.0);ap.add_argument('--vacio',type=float,default=.7);ap.add_argument('--workers',type=int,default=3)
 sys.exit(main(ap.parse_args()))
