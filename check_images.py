"""Find pictures, or parts of pictures, that appear more than once.

It compares figures inside one paper and between papers. It also looks for a
copied area inside one picture. It finds flipped, rotated and resized copies.

It does NOT decide if a repeat is wrong. Many repeats are normal.

1. Put PDFs you are allowed to use in "my_papers", or pictures in "my_images".
2. Run: python check_images.py
3. Open results/image_matches.
"""
import csv
import io
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from pypdf import PdfReader

# ---------------- Change these ----------------
PAPERS_FOLDER = "my_papers"
IMAGES_FOLDER = "my_images"
MIN_SIZE = 150      # skip small pictures such as logos and icons
MIN_MATCHES = 20    # raise this for fewer false alarms, lower it to catch more
# ----------------------------------------------

OUT = Path("results")
sift = cv2.SIFT_create(nfeatures=4000, contrastThreshold=0.02)


def load_images():
    """Read pictures from both folders as (name, gray image)."""
    images, scanned = [], 0
    folder = Path(IMAGES_FOLDER)
    for path in sorted(folder.rglob("*")) if folder.is_dir() else []:
        if path.suffix.lower() in (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"):
            add(images, str(path.relative_to(folder)), path.read_bytes())
    folder = Path(PAPERS_FOLDER)
    for path in sorted(folder.glob("*.pdf")) if folder.is_dir() else []:
        try:
            for number, page in enumerate(PdfReader(path).pages, 1):
                for k, picture in enumerate(page.images, 1):
                    add(images, f"{path.stem} page {number} image {k}", picture.data)
            scanned += 1
        except Exception as e:  # damaged or locked file
            print(f"- {path.name}: could not read all pictures ({type(e).__name__})")
    print(f"{len(images)} pictures found ({scanned} PDFs read)")
    return images


def add(images, name, data):
    try:
        gray = np.array(Image.open(io.BytesIO(data)).convert("L"))
    except Exception:
        print(f"- {name}: could not open")
        return
    if min(gray.shape) < MIN_SIZE:
        return
    scale = 1400 / max(gray.shape)
    if scale < 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    images.append((name, gray))


def photo_area(gray):
    """Mark photo-like areas, so text and charts on white are ignored."""
    white = (gray > 245).astype(np.float32)
    texture = cv2.GaussianBlur(gray.astype(np.float32) ** 2, (0, 0), 8) - cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 8) ** 2
    return (cv2.blur(white, (41, 41)) < 0.10) & (texture > 9)


def features(gray):
    points, desc = sift.detectAndCompute(gray, None)
    if desc is None:
        return np.empty((0, 2), np.float32), np.empty((0, 128), np.float32)
    ok = photo_area(gray)
    xy = np.array([p.pt for p in points], np.float32)
    keep = ok[xy[:, 1].astype(int).clip(0, gray.shape[0] - 1), xy[:, 0].astype(int).clip(0, gray.shape[1] - 1)]
    desc = np.sqrt(desc / (desc.sum(1, keepdims=True) + 1e-7))
    return xy[keep], desc[keep].astype(np.float32)


def similarity(a, b, move, src):
    """Lay the matched area of a over b and compare the actual pixels."""
    mask = np.zeros(a.shape, np.uint8)
    cv2.fillConvexPoly(mask, cv2.convexHull(src).astype(np.int32), 1)
    h, w = b.shape
    warped = cv2.warpAffine(a, move, (w, h), flags=cv2.INTER_AREA)
    area = (cv2.warpAffine(mask, move, (w, h), flags=cv2.INTER_NEAREST) > 0) & photo_area(b)
    if area.sum() < 1500:
        return 0.0
    x = cv2.GaussianBlur(warped, (0, 0), 1.2)[area].astype(float)
    y = cv2.GaussianBlur(b, (0, 0), 1.2)[area].astype(float)
    if x.std() < 2 or y.std() < 2:
        return 0.0
    return float(np.corrcoef(x, y)[0, 1])


def find_match(a, fa, b, fb, same=False):
    """Return the best (matches, similarity, points in a, points in b), or None."""
    best = None
    needed = max(8, MIN_MATCHES // 2) if same else MIN_MATCHES  # copied areas are smaller
    for flipped in (False, True):
        img, (xa, da) = (a, fa) if not flipped else (cv2.flip(a, 1), fa_flip(a))
        xb, db = fb
        if len(xa) < MIN_MATCHES or len(xb) < MIN_MATCHES:
            continue
        back = xa.copy()
        if flipped:
            back[:, 0] = a.shape[1] - 1 - back[:, 0]
        k = min(6 if same else 2, len(db))
        near = cv2.BFMatcher(cv2.NORM_L2).knnMatch(da, db, k=k)
        src, dst, orig = [], [], []
        for options in near:
            if same:  # ignore a point matching itself or its neighbours
                options = [m for m in options if np.hypot(*(back[m.queryIdx] - xb[m.trainIdx])) > 40]
            if not options:
                continue
            m = options[0]
            good = m.distance < 0.78 * options[1].distance if len(options) > 1 else m.distance < 0.35
            if good:
                src.append(xa[m.queryIdx]); dst.append(xb[m.trainIdx]); orig.append(back[m.queryIdx])
        if len(src) < needed:
            continue
        src, dst, orig = (np.array(v, np.float32) for v in (src, dst, orig))
        move, inlier = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4, maxIters=5000)
        if move is None:
            continue
        inlier = inlier.ravel() > 0
        size = np.hypot(move[0, 0], move[1, 0])
        spots = len(np.unique((dst[inlier] / 3).astype(int), axis=0))
        if spots < needed or not 0.2 < size < 5:
            continue
        score = similarity(img, b, move, src[inlier])
        if score >= (0.90 if same else 0.80) and (best is None or spots > best[0]):
            best = (spots, score, orig[inlier], dst[inlier])
    return best


_flip_cache = {}


def fa_flip(a):
    if id(a) not in _flip_cache:
        _flip_cache[id(a)] = features(cv2.flip(a, 1))
    return _flip_cache[id(a)]


def draw(a, b, match, path):
    """Save both pictures side by side with the matching areas boxed."""
    h = max(a.shape[0], b.shape[0])
    sheet = np.full((h, a.shape[1] + b.shape[1] + 20, 3), 255, np.uint8)
    sheet[:a.shape[0], :a.shape[1]] = a[..., None]
    sheet[:b.shape[0], a.shape[1] + 20:] = b[..., None]
    for points, shift in ((match[2], 0), (match[3], a.shape[1] + 20)):
        x, y, w, hh = cv2.boundingRect(points)
        cv2.rectangle(sheet, (x + shift, y), (x + shift + w, y + hh), (0, 90, 255), 4)
    cv2.imencode(".png", sheet)[1].tofile(str(path))


def main():
    folder = OUT / "image_matches"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("match_*.png"):
        old.unlink()
    images = load_images()
    feats = [features(g) for _, g in images]
    skipped = [n for (n, _), f in zip(images, feats) if len(f[0]) < MIN_MATCHES]
    rows = []
    for i, (name_a, a) in enumerate(images):
        for j in range(i, len(images)):
            name_b, b = images[j]
            match = find_match(a, feats[i], b, feats[j], same=i == j)
            if match:
                file = f"match_{len(rows) + 1:03d}.png"
                draw(a, b, match, folder / file)
                rows.append({"file": file, "picture_1": name_a, "picture_2": name_b,
                             "type": "inside one picture" if i == j else "between two pictures",
                             "matching_points": match[0], "similarity": f"{match[1]:.2f}"})
                print(f"- {file}: {name_a}  <->  {name_b}")
    with open(OUT / "image_matches.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, ["file", "picture_1", "picture_2", "type", "matching_points", "similarity"])
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} possible repeats. Open results/image_matches and look at each one.")
    if skipped:
        print(f"{len(skipped)} pictures had too little photo detail to compare (charts, text, plain blots). Check those by eye:")
        for name in skipped[:20]:
            print("  ", name)
    print("A repeat is a question, not proof of a mistake or of fraud.")


if __name__ == "__main__":
    main()
