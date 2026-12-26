"""Synthetic end-to-end demo. No personal data: fake names, drawn signature."""
import os
import pymupdf
from PIL import Image, ImageDraw
from .extract import extract_signature
from .stamp import stamp_pdf


def make_sample_signature(path):
    """Blue-pen style scribble on lined paper."""
    im = Image.new("RGB", (700, 420), (238, 240, 246))
    d = ImageDraw.Draw(im)
    for y in range(60, 420, 42):  # ruled lines
        d.line([(0, y), (700, y)], fill=(190, 200, 225), width=2)
    pts = [(120, 300), (180, 140), (215, 290), (255, 190), (300, 275),
           (345, 175), (390, 260), (450, 200), (520, 240), (590, 215)]
    d.line(pts, fill=(20, 30, 160), width=7, joint="curve")
    d.line([(110, 330), (600, 290)], fill=(20, 30, 160), width=6)
    im.save(path)
    return path


def make_sample_pdf(path):
    doc = pymupdf.open()
    p = doc.new_page()
    p.insert_text((70, 90), "EXAMPLE PRIVATE LIMITED", fontsize=16)
    p.insert_text((70, 120), "Board Resolution (sample document)", fontsize=12)
    p.insert_text((70, 170), "Resolved that the annual accounts be approved.",
                  fontsize=11)
    p.insert_text((70, 300), "For EXAMPLE PRIVATE LIMITED", fontsize=11)
    # signature blocks (name + Director + DIN) and a table mention to avoid
    p.insert_text((70, 430), "A. EXAMPLE", fontsize=12)
    p.insert_text((70, 448), "Director", fontsize=11)
    p.insert_text((70, 466), "DIN - 00000001", fontsize=11)
    p.insert_text((360, 430), "B. SAMPLE", fontsize=12)
    p.insert_text((360, 448), "Director", fontsize=11)
    p.insert_text((360, 466), "DIN - 00000002", fontsize=11)
    p.insert_text((70, 560), "Shareholding: A. EXAMPLE 5000 shares, "
                             "B. SAMPLE 5000 shares", fontsize=10)
    p.insert_text((70, 620), "Date: 1 January 2027    Place: Example City",
                  fontsize=11)
    doc.save(path)
    return path


def run_demo(outdir="signstamp-demo"):
    os.makedirs(outdir, exist_ok=True)
    photo = make_sample_signature(os.path.join(outdir, "sample-sign-photo.jpg"))
    sign_png = os.path.join(outdir, "sign.png")
    extract_signature(photo, sign_png)
    pdf = make_sample_pdf(os.path.join(outdir, "sample-doc.pdf"))
    signed = os.path.join(outdir, "sample-doc-signed.pdf")
    report = stamp_pdf(pdf, signed, [(sign_png, "A. EXAMPLE"),
                                     (sign_png, "B. SAMPLE")])
    doc = pymupdf.open(signed)
    preview = os.path.join(outdir, "preview.jpg")
    doc[0].get_pixmap(dpi=130).save(preview)
    return {"photo": photo, "sign_png": sign_png, "pdf": pdf,
            "signed": signed, "preview": preview, "report": report}
