"""Timeline-driven example delivery, with labelled placeholder sound and timing."""
import json
import math
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import wave

from vertical_scenes import draw

RATE=24000


def prepare(project,voice_dir=None):
    project=dict(project)
    if isinstance(project['beats'][0],list):
        project['beats']=[dict(t=i*5,narration=b[0],headline=b[1],events=[]) for i,b in enumerate(project['beats'])]
    starts=[b['t'] for b in project['beats']]
    if starts[0]!=0 or any(a>=b for a,b in zip(starts,starts[1:])):
        raise ValueError('Beat starts must begin at zero and increase.')
    project.setdefault('duration',20)
    if project['duration']-starts[-1]<2.5:raise ValueError('The final beat needs at least 2.5 seconds.')
    lines=project.get('lines')
    if not lines:
        lines=[dict(id=f'{i+1:02}',text=b['narration'],start=b['t'],end=starts[i+1] if i+1<len(starts) else project['duration']-3.7 if project['format']=='what-if' else project['duration']) for i,b in enumerate(project['beats'])]
    timeline=[];captions=[];all_words=[]
    for line in lines:
        line=dict(line);start=line['start'];tokens=line['text'].split()
        take=voice_dir/f"{line['id']}.wav" if voice_dir else None
        if take:
            if not take.is_file():raise ValueError(f"Missing voice take: {line['id']}.wav")
            with wave.open(str(take)) as w:duration=w.getnframes()/w.getframerate()
            line['path']=str(take.resolve());line['timing']='measured line duration; estimated word positions'
        else:
            duration=line.get('end',start+len(tokens)/2.3)-start
            line['timing']='estimated'
        end=start+duration;line['end']=end
        if timeline and start<timeline[-1]['end']:raise ValueError('Voice lines overlap; retime the project and shots.')
        if end>project['duration']:raise ValueError('Voice extends beyond the project duration.')
        weights=[len(w)+1 for w in tokens];total=sum(weights);cursor=start;words=[]
        for word,weight in zip(tokens,weights):
            span=duration*weight/total
            words.append(dict(text=word,start=cursor,end=cursor+span));cursor+=span
        if line.get('words'):
            words=line['words']
            if [w['text'] for w in words]!=tokens:
                raise ValueError('Aligned words must match the line text.')
            if any(w['start']<start or w['end']>end or w['end']<=w['start'] for w in words):
                raise ValueError('Aligned words must be inside the line window.')
            if any(a['end']-b['start']>1e-8 for a,b in zip(words,words[1:])):
                raise ValueError('Aligned words overlap.')
            line['timing']='supplied word alignment'
        for i in range(0,len(words),3):
            group=words[i:i+3];captions.append(dict(start=group[0]['start'],end=group[-1]['end'],text=' '.join(w['text'] for w in group)))
        all_words.extend(words);line['words']=words;timeline.append(line)
    project['lines']=timeline
    project.setdefault('cues',[dict(t=t,effect='tick',gain_db=-20) for t in starts])
    if project['format']=='cartoon' and not project.get('shots'):
        ends=starts[1:]+[project['duration']]
        project['shots']=[dict(id=i+1,t0=a,t1=b,kind='table',scale=1,pip='proud') for i,(a,b) in enumerate(zip(starts,ends))]
    shots=project.get('shots',[])
    if shots:
        if shots[0]['t0']!=0 or shots[-1]['t1']!=project['duration']:raise ValueError('Shot coverage does not match duration.')
        for a,b in zip(shots,shots[1:]):
            if abs(a['t1']-b['t0'])>1e-6:raise ValueError('Shot gap or overlap.')
    return project,captions,all_words


def effects(path,project):
    """Noise-burst foley stand-ins, never presented as recorded source effects."""
    duration=project['duration'];buf=[0.] * int(duration*RATE);rng=random.Random(5)
    for i in range(len(buf)):
        t=i/RATE
        # A quiet placeholder atmosphere makes an effects-only mix listenable.
        # With no voice, isolated transients cannot alone meet a loudness target
        # without an excessive crest factor. This stem remains replaceable.
        gain=.05 if project['format']=='essay' and 15.1<=t<15.5 else 1
        fade=min(1,t/.08,(duration-t)/.08)
        buf[i]=gain*fade*.008*(math.sin(2*math.pi*98*t)+.5*math.sin(2*math.pi*123*t))
    for cue in project.get('cues',[]):
        start=int(cue['t']*RATE);kind=cue.get('effect','tick');length=.35 if kind=='whoosh' else .12
        last=0
        for i in range(int(length*RATE)):
            u=i/(length*RATE);last+=.15*(rng.uniform(-1,1)-last)
            signal=last*math.sin(math.pi*u)**2 if kind=='whoosh' else last*math.exp(-u*8)
            if kind in ('impact','thud','bell','rumble'):signal+=math.sin(2*math.pi*(70 if kind!='bell' else 660)*i/RATE)*math.exp(-u*7)*.25
            if start+i<len(buf):buf[start+i]+=signal*10**(cue.get('gain_db',-12)/20)
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes(b''.join(struct.pack('<h',int(max(-1,min(1,v))*32767)) for v in buf))


def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def normalize_export(target,cartoon):
    """Measure the encoded mix, then normalize in a separate two-pass audio conform."""
    level=-16 if cartoon else -14
    # Leave headroom for AAC reconstruction; the final MP4 is measured separately.
    settings=f'I={level}:TP=-3:LRA=7'
    analysis=subprocess.run(['ffmpeg','-hide_banner','-i','video.mp4','-af',f'loudnorm={settings}:print_format=json','-f','null','-'],cwd=target,capture_output=True,text=True,check=True)
    stats=json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',analysis.stderr,re.S)[-1])
    (target/'loudness-pass1.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    measured=':'.join(f'{key}={stats[value]}' for key,value in [('measured_I','input_i'),('measured_TP','input_tp'),('measured_LRA','input_lra'),('measured_thresh','input_thresh'),('offset','target_offset')])
    subprocess.run(['ffmpeg','-v','error','-y','-i','video.mp4','-af',f'loudnorm={settings}:{measured}:linear=true,alimiter=limit=0.7079:level=false','-c:v','copy','-c:a','aac','-ar','48000','-movflags','+faststart','normalized.mp4'],cwd=target,check=True)
    (target/'normalized.mp4').replace(target/'video.mp4')


def render(args,project):
    target=args.output.resolve();target.mkdir(parents=True,exist_ok=True)
    project,captions,words=prepare(project,args.voice_dir)
    if not shutil.which('ffmpeg'):raise RuntimeError('Install FFmpeg and add it to PATH.')
    if args.voice and args.voice_dir:raise ValueError('Choose --voice or --voice-dir.')
    if any(line['timing']!='supplied word alignment' for line in project['lines']):
        print('ESTIMATED word positions; supply aligned timings for production.')
    if not args.voice and not args.voice_dir:
        print('Default audio is synthesized placeholder effects only; no voice included.')
    (target/'timeline.json').write_text(json.dumps(dict(total_duration=project['duration'],lines=project['lines'],captions=captions),indent=2),encoding='utf-8')
    (target/'captions.srt').write_text('\n'.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i,c in enumerate(captions)),encoding='utf-8')
    effects(target/'rest.wav',project)
    voice=args.voice.resolve() if args.voice else None
    if args.voice_dir:
        inputs=[];filters=[]
        for i,line in enumerate(project['lines']):
            inputs+=['-i',line['path']]
            filters.append(f"[{i}:a]adelay={round(line['start']*1000)}:all=1[v{i}]")
        filters.append(''.join(f'[v{i}]' for i in range(len(project['lines'])))+f"amix=inputs={len(project['lines'])}:normalize=0,apad,atrim=duration={project['duration']}[voice]")
        subprocess.run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',';'.join(filters),'-map','[voice]','voice.wav'],cwd=target,check=True)
        voice=target/'voice.wav'
    fps=12 if args.draft else 30;size='480x854' if args.draft else '1080x1920'
    audio=['-i','rest.wav'];mix=[]
    norm='loudnorm=I=-16:TP=-2:LRA=7' if project['format']=='cartoon' else 'loudnorm=I=-14:TP=-2:LRA=7'
    if voice:
        audio+=['-i',str(voice)]
        graph=f'[2:a]apad,asplit=2[side][voice];[1:a][side]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=300[duck];[duck][voice]amix=inputs=2:duration=first:normalize=0,{norm}[mix]'
        mix=['-filter_complex',graph,'-map','0:v','-map','[mix]']
    else:mix=['-af','acompressor=threshold=-30dB:ratio=4:attack=3:release=120:makeup=6','-map','0:v','-map','1:a']
    finish=['-vf','noise=alls=3:allf=t,eq=contrast=1.03:saturation=0.95'] if project['format']=='essay' else []
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',size,'-framerate',str(fps),'-i','pipe:0',*audio,*mix,*finish,'-c:v','libx264','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-t',str(project['duration']),'-movflags','+faststart','video.mp4']
    with subprocess.Popen(cmd,cwd=target,stdin=subprocess.PIPE) as proc:
        try:
            for i in range(round(project['duration']*fps)):
                t=i/fps;cap=next((c['text'] for c in captions if c['start']<=t<c['end']),'')
                line=next((l for l in project['lines'] if l['start']<=t<l['end']),None)
                proc.stdin.write(draw(project,t,cap,line,words,args.draft).tobytes())
        finally:proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('FFmpeg export failed.')
    normalize_export(target,project['format']=='cartoon')
    print(target/'video.mp4')
