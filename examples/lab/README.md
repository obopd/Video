# Style lab: the log-world scene three ways

- A: `python -m ytvideo examples/lab/logworld-a.yaml` (current scene)
- B: `python -m ytvideo examples/lab/logworld-b.yaml` (AI ink-wash plates in `animation/public/lab/` behind our animation)
- C: B plus the AI transition `examples/assets/hf/lab-ruler-to-city.mp4` spliced in where the ruler becomes the city:

      ffmpeg -i output/lab-b.mp4 -i assets/hf/lab-ruler-to-city.mp4 -filter_complex \
        "[1:v]setpts=(PTS-STARTPTS)/3.1+3.15/TB,scale=1920:1080:flags=lanczos,fps=30[t];[0:v][t]overlay=enable='between(t,3.15,4.45)':eof_action=pass[v]" \
        -map "[v]" -map 0:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy output/lab-c.mp4

`logworld-bg.yaml` renders only the quake-beat world (no text, no Axo) for restyle tests.
The scene's `layer: fg` prop plays `lab/city-restyled.mp4` behind the crisp overlay (not used: the restyle test lost the motion).
