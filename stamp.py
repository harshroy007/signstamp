"""Find signature blocks in a PDF and stamp a signature PNG above the name."""
import pymupdf

KEYWORDS = {"director", "din", "signature", "signatory", "designation",
            "proprietor", "partner", "authorised", "authorized"}


def find_name_spots(doc, name, page=None):
    """Return [(page_index, rect, score)] for name occurrences.

    Score = signature keywords (Director/DIN/Signature...) near/below name.
    Table mentions score 0; if any scored spot exists, unscored are dropped.
    """
    target = [t.strip(".,:") for t in name.strip().upper().split()]
    spots = []
    pages = [page] if page is not None else range(len(doc))
    for pi in pages:
        words = doc[pi].get_text("words")  # x0,y0,x1,y1,text,...
        upper = [w[4].upper().strip(".,:") for w in words]
        for i in range(len(words) - len(target) + 1):
            if upper[i:i + len(target)] != target:
                continue
            x0 = words[i][0]; y0 = words[i][1]
            x1 = words[i + len(target) - 1][2]; y1 = words[i][3]
            score = 0
            for w in words:
                if w[4].lower().strip(".,:-") in KEYWORDS:
                    if abs(w[0] - x0) < 90 and -10 < (w[1] - y1) < 70:
                        score += 1
            spots.append((pi, pymupdf.Rect(x0, y0, x1, y1), score))
    scored = [s for s in spots if s[2] > 0]
    return scored if scored else spots


def stamp_pdf(src, dst, pairs, page=None, at=None, dry_run=False,
              width=115, height=40):
    """pairs: [(sign_png, name), ...]. at: (x, y, w) manual placement."""
    doc = pymupdf.open(src)
    report = []
    if at:
        x, y, w = at
        pi = page or 0
        rect = pymupdf.Rect(x, y, x + w, y + height)
        report.append({"page": pi + 1, "name": pairs[0][1] if pairs else "manual",
                       "rect": [round(v, 1) for v in rect], "score": None})
        if not dry_run:
            doc[pi].insert_image(rect, filename=pairs[0][0],
                                 keep_proportion=True, overlay=True)
    else:
        for sign_png, name in pairs:
            spots = find_name_spots(doc, name, page=page)
            if not spots:
                report.append({"page": None, "name": name, "rect": None,
                               "score": 0, "error": "name not found"})
                continue
            for pi, name_rect, score in spots:
                rect = pymupdf.Rect(name_rect.x0 - 5, name_rect.y0 - height - 2,
                                    name_rect.x0 - 5 + width, name_rect.y0 - 2)
                report.append({"page": pi + 1, "name": name,
                               "rect": [round(v, 1) for v in rect],
                               "score": score})
                if not dry_run:
                    doc[pi].insert_image(rect, filename=sign_png,
                                         keep_proportion=True, overlay=True)
    if not dry_run:
        doc.save(dst)
    return report
