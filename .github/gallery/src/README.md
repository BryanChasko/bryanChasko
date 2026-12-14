# gallery sources

every webp in `../` is rebuilt from these scripts. last step is always `crt.py`.

| file             | source                                                       | build                                                                                                                                                                                      |
| ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| snowfall.webp    | procedural hex flakes, 24 frames, 60 degree turn loops clean | `build_snow.py`, then `crt.py --tint c`                                                                                                                                                    |
| fiona-hello.webp | fiona, hf11 hello + friend clips, 90 frames on the gpu box   | `render_readme_hello.py` (salute to friend hold, back up to the salute, no rest wrap; smile, blink, nod), `winter_plate_gen.py` seed 1214003, `composite_hello.py`, then `crt.py --tint n` |
| buddy-rain.webp  | sdxl turbo render, seed 1800000203                           | `buddy_white.py` (neutral white fur), `buddy_rain.py` (rain, window twinkle), then `crt.py`                                                                                                |
| snowpeople.webp  | sdxl turbo, seeds 1213001..1213008, best by score            | `snowpeople_gen.py`, `snowpeople_score.py`, `snowpeople_snow.py`, then `crt.py --width 640`                                                                                                |
| ../avatar.gif    | github avatar, ink on paper                                  | `avatar_gif.py` (paper grain, embossed ink, circling light, 20 frames)                                                                                                                     |

scores: `snowpeople_scores.json`, meta muse ember 1.1, four fields of 10. pick: seed 1213003 (tied 38 with 1213004, lower seed wins).
