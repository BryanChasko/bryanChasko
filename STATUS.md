# status

2026-12-14: crt winter readme. gallery is snowfall, fiona hello, buddy rain, snowpeople; logo is a crt webp; elsewhere links are crt buttons.

- removed (replaced by agent): gallery/src/render_sign.py (fiona now from render_readme_hello.py); the svg link button folder, gallery/src/buttons.py (link buttons became native markdown links); .github/logo.webp, .github/h-renders.svg (2026-12-14, pr after 9); .github/gallery/asl-fiona.webp, pumpkin-turntable.webp, latrodectus-trio.webp, sdxl-cat.webp; .github/whoami.svg, methodology.svg, links.svg (earlier pr 6)
- snowpeople scored by meta muse ember 1.1 (1.1 returned 500 backend_unavailable for about an hour, 1.0 scores were replaced)
- avatar: .github/avatar.gif is the animated avatar. github has no api for the profile picture, so it is uploaded by hand at github.com/settings/profile
- unreferenced, kept (not agent-made): .github/hardware.svg, status.svg, logout.svg. the readme now ends with one text status line
- link colors: github strips css from readmes, so link hue, hover glow and visited color stay github's own. links carry a persistent underline via <ins>
- 2026-12-14: whoami line trimmed (pr 13). scratch dir ~/work-tmp (94 MB of render checks for this readme) removed by build-lead
