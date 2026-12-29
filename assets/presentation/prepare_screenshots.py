"""Copy and crop synthetic E2E screenshots for the public presentation.

Source images come from the latest isolated end-to-end run. They contain only
synthetic data and are safe to use in the public course presentation.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "backend/runtime/e2e-runs/20261228104634-17556/artifacts"
OUT = Path(__file__).resolve().parent / "screenshots"

# file name -> (source name, crop box or None)
JOBS = {
    "new-session.png": ("17-1600-new-session.png", None),
    "question-card.png": ("02-question-edited.png", (180, 365, 1260, 1200)),
    "question-card-compact.png": ("02-question-edited.png", (180, 365, 1260, 780)),
    "reflection-fields.png": ("02-question-edited.png", (205, 676, 1245, 1200)),
    "retry-compare.png": ("04-retry-compared.png", None),
    "review-center.png": ("17-1600-review.png", None),
    "audio-review-draft.png": ("22-audio-review-draft.png", (220, 545, 1215, 1200)),
    "audio-review-applied.png": ("23-audio-review-applied.png", (220, 545, 1215, 1200)),
    "audio-player.png": ("21-audio-completed-segment-jump.png", (220, 238, 1215, 570)),
    "diagnosis.png": ("11-ai-diagnosis.png", (205, 220, 1255, 1120)),
    "usage-budget.png": ("14-session-usage-budget.png", (220, 330, 1235, 1190)),
    "home.png": ("17-1600-home.png", None),
}

OUT.mkdir(parents=True, exist_ok=True)
for target, (source, box) in JOBS.items():
    image = Image.open(SRC / source).convert("RGB")
    if box is not None:
        image = image.crop(box)
    image.save(OUT / target, optimize=True)
    print(f"{target}: {image.width}x{image.height}")
