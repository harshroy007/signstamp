import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pymupdf
from PIL import Image
from signstamp.demo import make_sample_signature, make_sample_pdf, run_demo
from signstamp.extract import extract_signature
from signstamp.stamp import stamp_pdf, find_name_spots


def test_extract_blue_ink_transparent(tmp_path):
    photo = make_sample_signature(str(tmp_path / "photo.jpg"))
    out, size = extract_signature(photo, str(tmp_path / "sign.png"))
    im = Image.open(out)
    assert im.mode == "RGBA" and size[0] > 100
    alpha = im.split()[3]
    assert alpha.getextrema()[1] > 200          # ink present
    assert alpha.getpixel((2, 2)) < 60          # corner transparent


def test_find_spots_prefers_signature_block(tmp_path):
    pdf = make_sample_pdf(str(tmp_path / "doc.pdf"))
    doc = pymupdf.open(pdf)
    spots = find_name_spots(doc, "A. EXAMPLE")
    assert len(spots) == 1 and spots[0][2] > 0  # table mention excluded


def test_stamp_places_image(tmp_path):
    photo = make_sample_signature(str(tmp_path / "photo.jpg"))
    sign, _ = extract_signature(photo, str(tmp_path / "sign.png"))
    pdf = make_sample_pdf(str(tmp_path / "doc.pdf"))
    out = str(tmp_path / "signed.pdf")
    report = stamp_pdf(pdf, out, [(sign, "A. EXAMPLE"), (sign, "B. SAMPLE")])
    assert len(report) == 2 and all(r["page"] == 1 for r in report)
    assert len(pymupdf.open(out)[0].get_images()) == 2


def test_dry_run_and_manual(tmp_path):
    photo = make_sample_signature(str(tmp_path / "photo.jpg"))
    sign, _ = extract_signature(photo, str(tmp_path / "sign.png"))
    pdf = make_sample_pdf(str(tmp_path / "doc.pdf"))
    out = str(tmp_path / "signed.pdf")
    report = stamp_pdf(pdf, out, [(sign, "A. EXAMPLE")], dry_run=True)
    assert report and not os.path.exists(out)
    report = stamp_pdf(pdf, out, [(sign, "manual")], at=(100, 100, 120))
    assert os.path.exists(out) and report[0]["page"] == 1


def test_demo_end_to_end(tmp_path):
    result = run_demo(str(tmp_path / "demo"))
    for key in ("photo", "sign_png", "signed", "preview"):
        assert os.path.getsize(result[key]) > 1000
    assert len(result["report"]) == 2
