"""QA de entrega, solo lectura (no modifica entradas; escribe sólo en --out).
Comprueba: subtitulos SRT contra el guion literal (palabras exactas, max N por cue, orden y solapes),
streams/duracion del MP4 frente a la voz, cola sin truncar, sonoridad/picos (ffmpeg ebur128)
y extrae cuadros en instantes pedidos para leerlos como hoja de contactos.

Uso:
  python qa_entrega.py --mp4 final.mp4 --srt subs.srt --guion guion.txt [--voz voz.mp3]
                       [--max-words 3] [--frames 36.4,36.7] --out qa_out/
Requiere ffmpeg/ffprobe en PATH; Pillow opcional para la hoja de cuadros.
"""
import argparse, json, os, re, subprocess, sys, hashlib

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate,channels,sample_rate:format=duration",
                        "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def srt_cues(path):
    txt = open(path, encoding="utf-8-sig").read().strip()
    cues = []
    for block in re.split(r"\n\s*\n", txt):
        lines = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", lines[1] if len(lines) > 1 else "")
        if not m: raise ValueError('Bloque SRT sin intervalo valido')
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000; b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append((a, b, " ".join(lines[2:])))
    return cues

def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind("Summary"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", s); p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return {"integrated_lufs": float(i.group(1)) if i else None, "true_peak_dbfs": float(p.group(1)) if p else None, "measurement_exit": r.returncode}

def tail_silence(path, thr=-50):
    r = subprocess.run(["ffmpeg", "-i", path, "-vn", "-af", f"silencedetect=n={thr}dB:d=0.3", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    return starts[-1] if starts else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mp4", required=True); ap.add_argument("--srt"); ap.add_argument("--guion")
    ap.add_argument("--voz"); ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--frames", default=""); ap.add_argument("--out", required=True)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    rep = {"mp4": os.path.abspath(a.mp4), "fails": [], "warnings": []}
    with open(a.mp4,'rb') as f:
        digest=hashlib.sha256()
        for chunk in iter(lambda:f.read(1024*1024),b''): digest.update(chunk)
    rep['sha256']=digest.hexdigest()
    pr = probe(a.mp4); rep["probe"] = pr
    dur = float(pr["format"]["duration"])
    kinds = [s["codec_type"] for s in pr["streams"]]
    decoded=subprocess.run(['ffmpeg','-v','error','-i',a.mp4,'-f','null','-'],capture_output=True)
    rep['full_decode_exit']=decoded.returncode
    if decoded.returncode: rep['fails'].append('No se pudo decodificar el archivo completo')
    if "audio" not in kinds: rep["fails"].append("MP4 sin pista de audio")
    if a.voz:
        vd = float(probe(a.voz)["format"]["duration"]); rep["voice_duration"] = vd
        if dur < vd: rep["fails"].append(f"video {dur:.2f}s mas corto que la voz {vd:.2f}s (VO truncada)")
        elif dur - vd > 2.0: rep["warnings"].append(f"cola de {dur - vd:.2f}s tras la voz")
    if "audio" in kinds:
        rep["loudness"] = loudness(a.mp4); rep["last_silence_start"] = tail_silence(a.mp4)
        tp = rep["loudness"]["true_peak_dbfs"]
        if rep['loudness']['measurement_exit'] or tp is None or rep['loudness']['integrated_lufs'] is None:
            rep['fails'].append('Medicion de sonoridad o pico no disponible')
        if tp is not None and tp > -1.0: rep["fails"].append(f"pico verdadero {tp} dBFS > -1")
    if a.srt:
        try: cues = srt_cues(a.srt)
        except ValueError as e:
            rep['fails'].append(str(e)); cues=[]
        rep["cues"] = len(cues)
        if not cues: rep['fails'].append('SRT sin bloques validos')
        for k, (s, e, t) in enumerate(cues):
            if len(t.split()) > a.max_words: rep["fails"].append(f"cue {k+1} con {len(t.split())} palabras: {t}")
            if e <= s: rep["fails"].append(f"cue {k+1} con duracion nula")
            if k and s < cues[k - 1][1] - 1e-3: rep["fails"].append(f"cue {k+1} solapa al anterior")
            if e > dur + 0.05: rep["fails"].append(f"cue {k+1} termina despues del video")
        if a.guion:
            g = open(a.guion, encoding="utf-8").read().split()
            sw = " ".join(t for _, _, t in cues).split()
            if sw != g:
                i = next((i for i, (x, y) in enumerate(zip(sw, g)) if x != y), min(len(sw), len(g)))
                rep["fails"].append(f"subtitulos != guion literal desde palabra {i}: {sw[i:i+4]} vs {g[i:i+4]}")
    if a.frames:
        paths = []
        for t in [float(x) for x in a.frames.split(",")]:
            p = os.path.join(a.out, f"cuadro-{t:06.2f}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", a.mp4, "-frames:v", "1", p], check=True)
            paths.append(p)
        try:
            from PIL import Image, ImageDraw
            w, h = 270, 480; S = Image.new("RGB", (w * len(paths), h + 24), (30, 30, 30)); d = ImageDraw.Draw(S)
            for i, p in enumerate(paths):
                S.paste(Image.open(p).convert("RGB").resize((w, h)), (i * w, 24)); d.text((i * w + 4, 4), os.path.basename(p), fill=(230, 230, 230))
            S.save(os.path.join(a.out, "hoja.jpg")); rep["sheet"] = os.path.join(a.out, "hoja.jpg")
        except ImportError:
            rep["warnings"].append("sin Pillow: cuadros sueltos, sin hoja")
        rep["frames"] = paths
    rep["status"] = "fail" if rep["fails"] else "pass (tecnico; no es aprobacion estetica)"
    json.dump(rep, open(os.path.join(a.out, "qa.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(rep["status"]); [print("FAIL", f) for f in rep["fails"]]; [print("warn", w) for w in rep["warnings"]]
    sys.exit(1 if rep["fails"] else 0)

if __name__ == "__main__":
    main()
