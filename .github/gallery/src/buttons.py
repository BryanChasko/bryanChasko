"""crt link buttons for the profile readme. one green, one size, so every link reads the same.

python3 .github/gallery/src/buttons.py   (run from the repo root)
"""
from xml.sax.saxutils import escape

GREEN = "#39ff6a"
FS = 17  # px, courier bold
CW = 10.25  # px per char at FS
H = 38

BUTTONS = {
    # elsewhere
    "site": "bryanchasko.com",
    "aws": "aws articles",
    "linkedin": "linkedin",
    "cdn": "AWS User Group Cloud Del Norte (Far West Texas & New Mexico)",
    "ne3d": "ne3d boston blender",
    # gallery captions
    "cap-snowfall": "blender snowfall",
    "cap-fiona": "sumerian hosts",
    "cap-buddy": "my cat, lora weight trained",
    "cap-snowpeople": "snowpeople, meta muse ember 1.1 scoring",
    # model labs
    "lab-ergo": "llm-amazon-ergo",
    "lab-spark": "llm-meta-muse-spark-open",
    "lab-glimmer": "llm-meta-muse-glimmer-open",
    "lab-pet": "llm-meta-muse-ember-pet-pipeline",
    "lab-buddy": "llm-meta-muse-ember-buddy-loop",
    "lab-handbook": "llm-meta-muse-code-handbook",
    # builds
    "jitsi": "jitsi at $0.24/month",
    "asl": "blender-asl-cheremes-public",
}


def svg(label):
    text = "[ " + label + " ]"
    w = int(len(text) * CW + 28)
    lab = escape(label)
    return f"""<svg viewBox="0 0 {w} {H}" width="{w}" height="{H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{lab}">
  <defs>
    <style>
      @keyframes glow {{ 0%,100% {{ opacity: 0.86; }} 50% {{ opacity: 1; }} }}
      .t {{ animation: glow 3.6s ease-in-out infinite; }}
    </style>
    <pattern id="s" patternUnits="userSpaceOnUse" width="{w}" height="3"><rect y="2" width="{w}" height="1" fill="#000" opacity="0.3"/></pattern>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="6" fill="#0a0a0a" stroke="{GREEN}" stroke-opacity="0.6"/>
  <text class="t" x="{w / 2}" y="{H / 2 + 6}" font-family="'Courier New',monospace" font-size="{FS}" font-weight="bold" fill="{GREEN}" text-anchor="middle">{escape(text)}</text>
  <rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="6" fill="url(#s)"/>
</svg>
"""


if __name__ == "__main__":
    for slug, label in BUTTONS.items():
        with open(f".github/links/{slug}.svg", "w") as f:
            f.write(svg(label))
        print(slug)
