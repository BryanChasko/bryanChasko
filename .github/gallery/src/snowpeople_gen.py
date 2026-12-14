import json, sys, time, urllib.request
import os
sys.path.insert(0, os.environ["SDXL_LAB"])  # checkout of llm-stability-sdxl-lab
from sdxl_lab.workflow import build_txt2img_graph, TURBO_PRESET
POS = ("three cheerful snowmen on a snowy rooftop at night, a neon blue alleyway glowing behind them, "
       "gentle snowfall, coal eyes, carrot noses, knit scarves in teal and lavender, "
       "cozy anime illustration, soft rim light, clean shapes")
NEG = "text, letters, watermark, logo, extra limbs, deformed, blurry, photo"
rec = []
for seed in range(1213001, 1213009):
    g = build_txt2img_graph(POS, NEG, seed=seed, filename_prefix=f"snowpeople-{seed}", **{k: v for k, v in TURBO_PRESET.items()})
    req = urllib.request.Request("http://localhost:8188/prompt", data=json.dumps({"prompt": g}).encode(), headers={"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    while True:
        h = json.load(urllib.request.urlopen(f"http://localhost:8188/history/{pid}"))
        if pid in h and h[pid].get("outputs"):
            img = h[pid]["outputs"]["8"]["images"][0]
            data = urllib.request.urlopen(f"http://localhost:8188/view?filename={img['filename']}&type=output").read()
            open(f"sp-{seed}.png", "wb").write(data)
            break
        time.sleep(1)
    rec.append({"seed": seed, "file": f"sp-{seed}.png"})
    print(seed, flush=True)
json.dump({"positive": POS, "negative": NEG, "preset": TURBO_PRESET, "graph": "sdxl_lab.workflow.build_txt2img_graph", "runs": rec}, open("gen.json", "w"), indent=2)
