# gallery sources

every webp in `../` is rebuilt from these scripts. last step is always `crt.py`.

| file             | source                                                       | build                                                                                       |
| ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| fiona-hello.webp | asl rig fiona, clip sign-hello, 72 frames, cpu cycles        | `render_sign.py`, crop 540x360, ping-pong, then `crt.py --tint n`                           |
| snowfall.webp    | procedural hex flakes, 24 frames, 60 degree turn loops clean | `build_snow.py`, then `crt.py --tint c`                                                     |
| buddy-rain.webp  | sdxl turbo render, seed 1800000203                           | `buddy_rain.py` (rain streaks, window twinkle), then `crt.py`                               |
| snowpeople.webp  | sdxl turbo, seeds 1213001..1213008, best by score            | `snowpeople_gen.py`, `snowpeople_score.py`, `snowpeople_snow.py`, then `crt.py --width 640` |
| ../logo.webp     | bryanchasko.com apple-touch-icon                             | glow pulse, then `crt.py --width 180`                                                       |

scores: `snowpeople_scores.json`, meta muse ember 1.1, four fields of 10. pick: seed 1213003 (tied 38 with 1213004, lower seed wins).
