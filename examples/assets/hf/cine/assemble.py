#!/usr/bin/env python3
"""The Four-Stroke: grade, frame, title and join the 14 shots into one film.

Run from anywhere:  python3 assemble.py [--only N ... | --join]   ->  examples/output/four-stroke.mp4
Inputs (this folder): rawN.mp4 (5 s clips), voN.mp3 (Grady VO), musicA/B/C.mp3.
Derived files go to work/ (gitignored).
"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'work')
OUT = os.path.abspath(os.path.join(HERE, '../../../output/four-stroke.mp4'))
os.makedirs(W, exist_ok=True)

F = {
    'mono': '/usr/share/fonts/truetype/freefont/FreeMono.ttf',  # Courier clone
    'serifi': '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',
    'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',
    'code': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf',
    'thin': '/usr/share/fonts/opentype/inter/Inter-Thin.otf',
    'light': '/usr/share/fonts/opentype/inter/InterDisplay-Light.otf',
    'black': '/usr/share/fonts/opentype/inter/Inter-Black.otf',
}

LB = 138  # bar height for 2.39:1 inside 1920x1080
GRAIN = lambda n: f'noise=alls={n}:allf=t+u'
LETTERBOX = f'drawbox=y=0:w=iw:h={LB}:color=black:t=fill,drawbox=y=ih-{LB}:w=iw:h={LB}:color=black:t=fill'
def GLOW(s, o):  # bloom: screen a blurred copy over itself
    return f'format=gbrp,split[g0][g1];[g1]gblur=sigma={s}[g2];[g0][g2]blend=all_mode=screen:all_opacity={o},format=yuv420p'

# genre stamp (lower left, sits inside the bottom bar when letterboxed) + optional title
# (idx, clip, grade, stamp font, stamp, title font, title, title size, title y, title colour, xfade into next, xfade dur)
SHOTS = [
    (0, 'hue=s=0,eq=contrast=1.45:brightness=-0.03,' + GRAIN(24) + ',vignette=PI/4',
     'mono', 'NOIR  1947', None, None, 0, 0, None, 'fadeblack', 0.7),
    (1, 'eq=saturation=1.35:contrast=1.08,' + GLOW(14, 0.35) + ',' + LETTERBOX,
     'light', 'NEON  2049', None, None, 0, 0, None, 'fade', 1 / 24),
    (2, 'colorbalance=rs=0.04:bs=-0.04,eq=contrast=1.1,vignette=PI/3.5',
     'light', 'MACRO', None, None, 0, 0, None, 'dissolve', 0.8),
    (3, 'eq=saturation=0.75:brightness=0.02,colorbalance=bs=0.05:bm=0.03',
     'serif', 'SYMMETRY', None, None, 0, 0, None, 'fadewhite', 0.8),
    (4, 'curves=all=0/0.08 1/0.96,eq=saturation=1.15,' + GLOW(22, 0.45),
     'serifi', 'dream', 'serifi', 'I · Intake', 84, 60, '0x3d2c58', 'fade', 1 / 24),
    (5, 'colorbalance=rs=-0.12:gs=0.08:bs=-0.06:rm=-0.08:gm=0.06,eq=contrast=1.3:brightness=-0.04,' + GRAIN(14) + ',vignette=PI/3',
     'code', 'THRILLER', 'code', 'II // COMPRESSION', 62, 150, '0x9dffb0', 'fadewhite', 0.25),
    (6, 'colorbalance=rs=-0.08:bs=0.10:rm=0.04:bm=-0.04:rh=0.10:bh=-0.12,eq=contrast=1.18:saturation=1.2,' + LETTERBOX,
     'black', 'BLOCKBUSTER', 'black', 'III · POWER', 96, 190, 'white', 'fade', 1 / 24),
    (7, "crop=iw-24:ih-24:12+5*sin(t*7.3):12+4*sin(t*5.1),scale=1440:1080,"
        "colorbalance=rs=0.08:gs=0.03:bs=-0.10,curves=all=0/0.06 1/0.92,eq=brightness='0.025*sin(t*41)':eval=frame,"
        + GRAIN(34) + ',vignette=PI/3.2,pad=1920:1080:240:0:black',
     'mono', '16MM  1974', 'mono', 'IV. EXHAUST', 72, 140, '0xffd27a', 'dissolve', 0.6),
    (8, 'eq=saturation=1.45:contrast=1.05,split[t0][t1];[t1]gblur=sigma=9[tb];[t0]crop=iw:ih*0.42:0:ih*0.30[tc];[tb][tc]overlay=0:H*0.30',
     'light', 'MINIATURE', None, None, 0, 0, None, 'pixelize', 0.5),
    (9, 'eq=contrast=1.1,' + GRAIN(8),
     'code', 'THERMAL', 'code', 'IR CAM 02   //   6,000 RPM   //   REC', 30, 70, '0xffffff', 'fadeblack', 0.8),
    (10, 'colorbalance=rs=0.08:gs=0.02:bs=-0.10:rh=0.05,eq=saturation=1.1,' + GLOW(26, 0.3) + ',' + LETTERBOX,
     'serifi', 'golden hour', None, None, 0, 0, None, 'dissolve', 1.2),
    (11, 'colorbalance=bs=0.06:bm=0.04,eq=contrast=1.08,vignette=PI/4,' + LETTERBOX,
     'thin', 'COSMOS', 'thin', 'INTAKE  ·  COMPRESSION  ·  POWER  ·  EXHAUST', 46, 48, 'white', 'circleopen', 0.8),
    (12, 'eq=contrast=1.12:saturation=1.2,' + GLOW(10, 0.25),
     'light', 'LONG EXPOSURE', 'black', 'SUCK · SQUEEZE · BANG · BLOW', 74, 150, 'white', 'fadeblack', 1.0),
    (13, 'eq=contrast=1.15:brightness=-0.02,vignette=PI/4', None, None,
     'thin', 'T H E    F O U R - S T R O K E', 70, 190, 'white', None, 0),
]
CLIP = 5.0  # usable seconds of each clip
LEAD, TAIL = 0.3, 0.55


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'FAILED: {" ".join(cmd)}\n{r.stderr[-3000:]}')
    return r.stdout


def dur(p):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def prep_vo(i):
    src, dst = f'{HERE}/vo{i}.mp3', f'{W}/vo{i}.wav'
    if not os.path.exists(src):
        return None
    if not os.path.exists(dst):
        trim = 'silenceremove=start_periods=1:start_threshold=-45dB'
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af',
             f'{trim},areverse,{trim},areverse,atempo=1.06', '-ar', '48000', '-ac', '1', dst])
    return dst


def alpha(t0, t1, f=0.6):
    return f"alpha='if(lt(t,{t0}),0,if(lt(t,{t0}+{f}),(t-{t0})/{f},if(lt(t,{t1}-{f}),1,if(lt(t,{t1}),({t1}-t)/{f},0))))'"


def text(font, s, size, y, color, t0, t1, x='(w-text_w)/2'):
    s = s.replace(',', '\\,')
    return (f"drawtext=fontfile={F[font]}:text='{s}':fontsize={size}:fontcolor={color}:"
            f"x={x}:y={y}:{alpha(t0, t1)}")


def render_shot(i, L, xd_in):
    c, grade, sf, stamp, tf, title, tsz, ty, tcol, _, xd_out = SHOTS[i]
    out = f'{W}/s{i}.mp4'
    speed = L / CLIP
    # slow clips that must outlast 5 s; motion-compensated so it stays smooth
    base = 'fps=24'
    if speed > 1.02:
        base = (f'setpts={speed:.4f}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:'
                'me_mode=bidir:vsbmc=1')
    v = (f'[0:v]{base},trim=0:{L:.3f},setpts=PTS-STARTPTS,'
         'scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,'
         'pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,')
    if i == 7:  # 4:3 shot: undo the pad, the grade re-pads after gate weave
        v = v.replace('pad=1920:1080:(ow-iw)/2:(oh-ih)/2,', '')
    v += grade
    tin, tout = xd_in + 0.2, L - xd_out - 0.15
    if stamp:
        v += ',' + text(sf, stamp, 30, 'h-84', 'white@0.85', tin, tout, x='96')
    if title:
        v += ',' + text(tf, title, tsz, ty, tcol, tin + 0.3, tout)
    v += ',format=yuv420p[v]'
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{HERE}/raw{c}.mp4', '-filter_complex', v,
         '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-r', '24', out])
    return out


def main():
    vos = [prep_vo(i) for i in range(len(SHOTS))]
    vlen = [dur(p) if p else 0 for p in vos]
    xds = [s[-1] for s in SHOTS]
    lens, starts, t = [], [], 0.0
    for i in range(len(SHOTS)):
        xd_in = xds[i - 1] if i else 0
        need = xd_in + LEAD + vlen[i] + TAIL + xds[i]
        L = max(CLIP, need) if vos[i] else 6.0
        lens.append(round(L, 3)); starts.append(t)
        t += L - xds[i]
    total = t + 0  # last xd is 0
    for i, L in enumerate(lens):
        print(f'shot {i:2d}  start {starts[i]:6.2f}  len {L:5.2f}  vo {vlen[i]:4.2f}')
    print(f'total {total:.2f}s')

    jobs = [i for i in range(len(SHOTS)) if '--only' not in sys.argv or str(i) in sys.argv]
    if '--join' in sys.argv:  # reuse rendered shots
        jobs = []
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda i: render_shot(i, lens[i], xds[i - 1] if i else 0), jobs))
    if '--only' in sys.argv:
        return

    # rendered shots land on whole frames; re-time from what was actually written
    lens = [dur(f'{W}/s{i}.mp4') for i in range(len(SHOTS))]
    starts, t = [], 0.0
    for i, L in enumerate(lens):
        starts.append(t); t += L - xds[i]
    total = t

    # video: xfade chain
    inputs, fc = [], []
    for i in range(len(SHOTS)):
        inputs += ['-i', f'{W}/s{i}.mp4']
    prev = '[0:v]'
    for i in range(len(SHOTS) - 1):
        name = SHOTS[i][-2]
        fc.append(f'{prev}[{i + 1}:v]xfade=transition={name}:duration={xds[i]:.4f}:offset={starts[i + 1]:.4f}[x{i}]')
        prev = f'[x{i}]'
    fc.append(f'{prev}fade=t=out:st={total - 1.2:.2f}:d=1.2,format=yuv420p[vout]')

    # voice: each line enters just after its incoming transition
    n = len(SHOTS)
    vo_lbl = []
    for i, p in enumerate(vos):
        if not p:
            continue
        k = len(inputs) // 2
        inputs += ['-i', p]
        d = int((starts[i] + (xds[i - 1] if i else 0) + LEAD) * 1000)
        fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={d}|{d}[vo{i}]')
        vo_lbl.append(f'[vo{i}]')
    fc.append(f'{"".join(vo_lbl)}amix=inputs={len(vo_lbl)}:normalize=0,asplit[voice][side]')

    # music: three moods, crossfaded at the section joins (shots 0-3, 4-9, 10-13)
    sec = [('musicA', 0, 4), ('musicB', 4, 10), ('musicC', 10, n)]
    m_lbl = []
    for j, (m, a, b) in enumerate(sec):
        k = len(inputs) // 2
        inputs += ['-i', f'{HERE}/{m}.mp3']
        s0 = max(0, starts[a] - (1.0 if j else 0))
        s1 = total if b == n else starts[b] + 1.0
        L = s1 - s0
        fin = 0.05 if j == 0 else 1.5
        fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{L:.3f},'
                  f'afade=t=in:d={fin},afade=t=out:st={L - 1.8:.3f}:d=1.8,'
                  f'adelay={int(s0 * 1000)}|{int(s0 * 1000)}[m{j}]')
        m_lbl.append(f'[m{j}]')
    fc.append(f'{"".join(m_lbl)}amix=inputs=3:normalize=0,volume=0.30[mus]')
    fc.append('[mus][side]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=450[duck]')
    fc.append(f'[voice][duck]amix=inputs=2:normalize=0,atrim=0:{total:.3f},'
              f'afade=t=out:st={total - 1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc),
         '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT])
    print(OUT, f'{dur(OUT):.2f}s')


if __name__ == '__main__':
    main()
