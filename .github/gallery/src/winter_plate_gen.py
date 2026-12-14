import json, os, sys, time, urllib.request
sys.path.insert(0, os.environ["SDXL_LAB"])
from sdxl_lab.workflow import build_txt2img_graph, TURBO_PRESET
POS = ("winter evening background plate, snowy pine trees at the edge of a quiet village, "
       "warm string lights softly out of focus, gentle snowfall, deep blue dusk sky, "
       "soft painterly illustration, shallow depth of field, empty scene")
NEG = "people, person, figure, animal, text, letters, watermark, logo, frame"
runs = []
for seed in range(1214001, 1214005):
    g = build_txt2img_graph(POS, NEG, seed=seed, filename_prefix=f"winterbg-{seed}", **TURBO_PRESET)
    pid = json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:8188/prompt", data=json.dumps({"prompt": g}).encode(), headers={"Content-Type": "application/json"})))["prompt_id"]
    while True:
        h = json.load(urllib.request.urlopen(f"http://localhost:8188/history/{pid}"))
        if pid in h and h[pid].get("outputs"):
            img = h[pid]["outputs"]["8"]["images"][0]
            open(f"bg-{seed}.png", "wb").write(urllib.request.urlopen(f"http://localhost:8188/view?filename={img['filename']}&type=output").read())
            break
        time.sleep(1)
    runs.append(seed)
json.dump({"positive": POS, "negative": NEG, "preset": TURBO_PRESET, "seeds": runs}, open("gen_bg.json", "w"), indent=2)
