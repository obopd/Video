#!/usr/bin/env python3
"""Alpen: a quiet day in the Swiss Alps, dawn to night.

python3 assemble.py  ->  examples/output/alpen.mp4
Inputs (this folder): rawN.mp4 (Hailuo clips), music.mp3, sfx/*.mp3 (Epidemic Sound,
not committed: licensed per video, re-download for a new cut).
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '../../../output/alpen.mp4'))
XD = 1.2  # cross-dissolve seconds
CAP = {0: 4.4, 9: 4.2, 10: 4.6}  # these clips drift into oversaturated colour late; cut before it
# (ambience file, start offset in s, ambience gain) per shot, dawn -> night
AMB = [('dawn', 5, 0.9), ('dawn', 70, 0.8), ('lake', 10, 1.0), ('falls', 20, 0.8),
       ('cows', 5, 0.7), ('cows', 40, 0.9), ('train', 9, 0.9), ('wind', 30, 0.6),
       ('cows', 80, 0.5), ('village', 10, 0.9), ('night', 10, 1.0)]
# restrained film look: soft contrast, a touch of warmth, lifted blacks, fine grain
GRADE = ("scale=1920:-2:flags=lanczos,crop=1920:1080,setsar=1,"
         "curves=all='0/0.025 0.5/0.49 1/0.975',colorbalance=rs=0.015:bs=-0.015,"
         "eq=saturation=0.94,noise=alls=5:allf=t,vignette=PI/6")
TITLE = ("drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Thin.otf:text='A L P E N':"
         "fontsize=64:fontcolor=white:x=(w-text_w)/2:y=h*0.72:"
         "alpha='if(lt(t,1.2),0,if(lt(t,2.2),(t-1.2),if(lt(t,3.0),1,if(lt(t,3.8),(3.8-t)/0.8,0))))'")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'FAILED: {" ".join(cmd)}\n{r.stderr[-3000:]}')
    return r.stdout


def dur(p):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def main():
    n = len(AMB)
    lens = [min(dur(f'{HERE}/raw{i}.mp4'), CAP.get(i, 99)) for i in range(n)]
    starts, t = [], 0.0
    for L in lens:
        starts.append(t); t += L - XD
    total = t + XD
    inputs, fc = [], []
    for i in range(n):
        inputs += ['-i', f'{HERE}/raw{i}.mp4']
        g = GRADE + (',' + TITLE if i == 0 else '')
        fc.append(f'[{i}:v]fps=24,trim=0:{lens[i]:.3f},setpts=PTS-STARTPTS,{g},format=yuv420p[v{i}]')
    prev = '[v0]'
    for i in range(1, n):
        fc.append(f'{prev}[v{i}]xfade=transition=fade:duration={XD}:offset={starts[i]:.3f}[x{i}]')
        prev = f'[x{i}]'
    fc.append(f'{prev}fade=t=in:d=1.5,fade=t=out:st={total - 2.5:.3f}:d=2.5[vout]')

    # ambience: one bed per shot, overlapping across each dissolve
    amb = []
    for i, (name, off, gain) in enumerate(AMB):
        k = inputs.count('-i')
        inputs += ['-ss', str(off), '-i', f'{HERE}/sfx/{name}.mp3']
        L = lens[i]
        d = int(starts[i] * 1000)
        fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{L:.3f},'
                  f'afade=t=in:d={XD},afade=t=out:st={L - XD:.3f}:d={XD},volume={gain},adelay={d}|{d}[a{i}]')
        amb.append(f'[a{i}]')
    k = inputs.count('-i')
    inputs += ['-i', f'{HERE}/music.mp3']
    fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},'
              f'afade=t=in:d=3,afade=t=out:st={total - 5:.3f}:d=5,volume=0.55[mus]')
    fc.append(f'{"".join(amb)}[mus]amix=inputs={n + 1}:normalize=0,atrim=0:{total:.3f},'
              'loudnorm=I=-16:TP=-1.5:LRA=11[aout]')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc),
         '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT])
    print(OUT, f'{dur(OUT):.2f}s (expected {total:.2f})')


if __name__ == '__main__':
    main()
