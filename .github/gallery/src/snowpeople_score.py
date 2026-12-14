import base64, io, json, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
KEY = sys.stdin.read().strip()
MODEL = "muse-ember-1.1"
RUBRIC = ("score this image for a github profile banner, 1 to 10 per field, integers. "
          "fields: anatomy (snowpeople read as clean snowmen, no extra limbs or broken faces), "
          "composition (clear subjects, readable at 300px wide), winter (snow, night, cozy mood), "
          "artifacts (10 = no smears, melted text or glitches). "
          'reply only json: {"anatomy":n,"composition":n,"winter":n,"artifacts":n,"note":"one short sentence"}')
def b64(p):
    im = Image.open(p).convert("RGB"); im.thumbnail((768, 768)); buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    return base64.b64encode(buf.getvalue()).decode()
def one(seed):
    p = f"sp-{seed}.png"
    body = {"model": MODEL, "max_tokens": 3000, "reasoning_effort": "low", "messages": [{"role": "user", "content": [
        {"type": "text", "text": RUBRIC}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64(p)}}]}]}
    for att in range(7):
        try:
            req = urllib.request.Request("https://api.meta.ai/v1/chat/completions", data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
            r = json.load(urllib.request.urlopen(req, timeout=180))
            txt = r["choices"][0]["message"]["content"].strip()
            if txt.startswith("```"): txt = txt.split("\n", 1)[1].rsplit("```", 1)[0]
            s = json.loads(txt)
            s["total"] = sum(s[k] for k in ("anatomy", "composition", "winter", "artifacts"))
            return {"seed": seed, "model": r.get("model", MODEL), "usage": r.get("usage"), **s}
        except urllib.error.HTTPError as e:
            if e.code in (408, 409, 429) or e.code >= 500: time.sleep(min(2 ** att * 2, 60)); continue
            return {"seed": seed, "error": f"http {e.code}"}
        except (json.JSONDecodeError, KeyError) as e:
            time.sleep(1); continue
    return {"seed": seed, "error": "retries exhausted"}
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, range(1213001, 1213009)))
json.dump(res, open("scores.json", "w"), indent=2)
for r in sorted(res, key=lambda r: -r.get("total", 0)): print(r.get("seed"), r.get("total"), r.get("model"), r.get("note") or r.get("error"))
