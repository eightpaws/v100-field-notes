#!/usr/bin/env python3
"""The second step for A3: one pass x4 with stretching against two passes x4."""
import glob
import json
import os

import cv2
import numpy as np
import torch
from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer

SRC = "/srv/media/projects/print-check"
OUT = "/srv/media/projects/print-check/a3"
WEIGHTS = "/srv/media/projects/upscale-bench/RealESRGAN_x4plus.pth"
TARGET = 4961  # A3 at 300 dpi on the short side
os.makedirs(OUT, exist_ok=True)


def sharp(bgr):
    return round(float(np.std(cv2.Laplacian(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), cv2.CV_32F))), 2)


def main():
    src = [f for f in glob.glob(os.path.join(SRC, "*.jpg"))][:3]
    print("cards:", len(src))
    model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    up = RealESRGANer(scale=4, model_path=WEIGHTS, model=model, tile=256, tile_pad=16,
                      pre_pad=0, half=True, device=torch.device("cuda"))

    rows = []
    for f in src:
        img = cv2.imread(f, cv2.IMREAD_COLOR)          # this is already 2560 after the first pass
        # option A: one pass stretched to 4961
        a = cv2.resize(img, (TARGET, TARGET), interpolation=cv2.INTER_LANCZOS4)
        # option B: second pass x4, then compression to 4961
        b_big, _ = up.enhance(img, outscale=4)
        b = cv2.resize(b_big, (TARGET, TARGET), interpolation=cv2.INTER_AREA)

        rows.append({
            "file": os.path.basename(f),
            "one_pass": sharp(a),
            "two_passes": sharp(b),
            "size": f"{TARGET}x{TARGET}",
        })
        print(f"{os.path.basename(f)[:26]:28} one {rows[-1]['one_pass']:7} | "
              f"two {rows[-1]['two_passes']:7}", flush=True)
        cv2.imwrite(os.path.join(OUT, "two_pass_" + os.path.basename(f)), b,
                    [cv2.IMWRITE_JPEG_QUALITY, 92])

    if rows:
        a = round(sum(r['one_pass'] for r in rows) / len(rows), 2)
        b = round(sum(r['two_passes'] for r in rows) / len(rows), 2)
        summary = {
            "cards": len(rows),
            "sharpness_one_pass": a,
            "sharpness_two_passes": b,
            "gain_percent": round(100.0 * (b - a) / a, 1) if a else 0,
            "dpi_A3": round(TARGET / (297 / 25.4)),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=1))
        json.dump({"summary": summary, "rows": rows},
                  open(os.path.join(OUT, "result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
