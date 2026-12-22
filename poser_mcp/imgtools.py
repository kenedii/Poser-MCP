"""Local (outside-Poser) image utilities used by the MCP server: compare a render with a reference."""
import os

import numpy as np
from PIL import Image


def _load(path, size=None, box=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(tuple(int(b) for b in box))
    if size and im.size != tuple(size):
        im = im.resize(tuple(size), Image.LANCZOS)
    return im


def _ssim(a, b):
    """Mean SSIM on luminance with an 8x8 box window (no scipy needed)."""
    def box(x, k=8):
        c = np.cumsum(np.cumsum(np.pad(x, ((1, 0), (1, 0))), 0), 1)
        return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mu_a, mu_b = box(a), box(b)
    va = box(a * a) - mu_a ** 2
    vb = box(b * b) - mu_b ** 2
    cov = box(a * b) - mu_a * mu_b
    s = ((2 * mu_a * mu_b + C1) * (2 * cov + C2)) / ((mu_a ** 2 + mu_b ** 2 + C1) * (va + vb + C2))
    return float(s.mean())


def image_compare(image, reference, out=None, crop=None, reference_crop=None, grid=4):
    """Compare `image` (e.g. a render) to `reference`; returns metrics plus a side-by-side/diff sheet path.

    crop / reference_crop: optional [left, top, right, bottom] boxes (pixels) applied before comparing, so you can
    score one region (e.g. just the character).  The image is resized to the reference size.
    grid: also report mean error per cell of a grid x grid split (find which region is worst)."""
    ref = _load(reference, box=reference_crop)
    img = _load(image, size=ref.size, box=crop)
    if img.size != ref.size:
        img = img.resize(ref.size, Image.LANCZOS)
    A = np.asarray(img, np.float64)
    B = np.asarray(ref, np.float64)
    d = np.abs(A - B)
    mse = float((d ** 2).mean())
    psnr = float("inf") if mse == 0 else float(10 * np.log10(255 ** 2 / mse))
    la = A @ [0.299, 0.587, 0.114]
    lb = B @ [0.299, 0.587, 0.114]
    ssim = _ssim(la, lb)
    mean_col = (A.reshape(-1, 3).mean(0) - B.reshape(-1, 3).mean(0)).round(1).tolist()
    H, W = la.shape
    cells = []
    dm = d.mean(2)
    for gy in range(grid):
        row = []
        for gx in range(grid):
            row.append(round(float(dm[gy * H // grid:(gy + 1) * H // grid, gx * W // grid:(gx + 1) * W // grid].mean()), 1))
        cells.append(row)
    # heat map: black = match, yellow/white = large error
    e = np.clip(dm / 96.0, 0, 1)
    heat = np.stack([np.clip(e * 2.2, 0, 1), np.clip(e * 1.6 - 0.25, 0, 1), np.clip(e * 3 - 2, 0, 1)], 2)
    heat_im = Image.fromarray((heat * 255).astype(np.uint8))
    sheet_w = 3 * W
    sheet = Image.new("RGB", (sheet_w, H), (0, 0, 0))
    sheet.paste(img, (0, 0))
    sheet.paste(ref, (W, 0))
    sheet.paste(heat_im, (2 * W, 0))
    if max(sheet.size) > 2400:
        s = 2400.0 / max(sheet.size)
        sheet = sheet.resize((int(sheet.size[0] * s), int(sheet.size[1] * s)), Image.LANCZOS)
    if out is None:
        root, _ = os.path.splitext(image)
        out = root + "_compare.png"
    sheet.save(out)
    worst = max(((cells[y][x], (x, y)) for y in range(grid) for x in range(grid)))
    return {"psnr_db": round(psnr, 2), "ssim": round(ssim, 4), "mean_abs_error": round(float(d.mean()), 2),
            "mean_color_offset_rgb": mean_col, "grid_mean_abs_error": cells,
            "worst_cell_xy": worst[1], "size": list(ref.size), "sheet": out,
            "sheet_layout": "left=image, middle=reference, right=error heatmap"}
