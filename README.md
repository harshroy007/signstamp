# SignStamp 🪄

**Paper signature photo → transparent stamp → signed PDF, automatically above the name.**

Your CA sends five PDFs on WhatsApp at 6:30 pm. "Sign ASAP, both directors."
One director is in another city. Printing, signing, scanning, merging — an hour
of running around, for a signature that takes two seconds on paper.

SignStamp does it in under a minute:

1. Each signatory signs on paper and sends a phone photo.
2. SignStamp extracts just the ink — paper, ruled lines and shadow disappear —
   into a transparent PNG stamp.
3. It reads the PDF, finds each signature block (name + Director/DIN/Signature),
   and stamps the signature right above the name, on every page where needed.
   Table mentions of the same name are skipped.
4. You review the signed PDF and send it back.

Born from a real evening of exactly this problem. Ship fast, fail fast.

## Quickstart (10 minutes, most of it coffee)

```bash
git clone <this-repo> && cd signstamp
python3 -m venv .venv && .venv/bin/pip install -e .

# See it work end-to-end with synthetic data (no personal data):
.venv/bin/signstamp demo
# -> signstamp-demo/sample-doc-signed.pdf + preview.jpg
```

## Real usage

```bash
# 1. Extract signature from a photo (blue or black pen, any paper)
signstamp extract my-sign-photo.jpg -o my-sign.png
signstamp extract sister-sign.jpg  -o sister-sign.png

# 2. Check where it will stamp, changing nothing
signstamp stamp report.pdf --sign my-sign.png --name "YOUR NAME" --dry-run

# 3. Stamp. Multiple signatories: repeat --sign/--name pairs.
signstamp stamp report.pdf -o report-signed.pdf \
  --sign my-sign.png     --name "YOUR NAME" \
  --sign sister-sign.png --name "SISTER NAME"
```

Options: `--page N` (one page only), `--at x,y,width` (manual placement when
name detection fails), `--threshold` on extract (lower = keep fainter ink).

Tips for a clean extraction: blue pen, big clear signature, photo straight
from above, good light, no shadow across the ink.

## How it works

```mermaid
flowchart TD
    A[Signature photo<br/>ink on paper] --> B[Ink extraction<br/>Pillow + NumPy colour threshold]
    B --> C[Transparent PNG stamp]
    D[Unsigned PDF] --> E[Find signature blocks<br/>PyMuPDF text + coordinates]
    E --> F[Name + Director/DIN nearby?<br/>table mentions skipped]
    C --> G[Stamp above name<br/>every matching page]
    F --> G
    G --> H[Signed PDF<br/>you review, then send]
```

- **Extraction:** blue pen = blue channel clearly above red; black pen = very
  dark neutral pixels. Everything else (paper, lines, shadow) → transparent.
  Auto-cropped to the ink.
- **Detection:** PDF text carries coordinates for every word. SignStamp finds
  the printed name, scores nearby keywords (Director, DIN, Signature,
  Proprietor...), and stamps above scored blocks only.
- **Stamping:** the PNG is placed as an overlay; the PDF text is untouched.
  The tool reports page + coordinates of every stamp so you can verify.

## ⚠️ Consent and legal note — read this

- **Only ever stamp a signature with the signatory's clear consent**, for the
  specific documents they agreed to sign. Anything else is forgery.
- **Check the recipient accepts this.** Some filings need a wet-ink original
  or a digital signature certificate (DSC). Ask your CA/bank first.
- **The extracted PNG is a stamp anyone can reuse.** Treat it like the
  signature itself: keep it private, and **delete it when the job is done**.
  The included `.gitignore` already excludes `sign.png` and `*-signed.pdf`.
- This tool places an image of a signature; it is not a cryptographic
  digital signature and does not prove who signed.

## Limits (v0.1, honest list)

- Scanned/image-only PDFs have no text coordinates → use `--at` manual mode
  (OCR support is the obvious next step).
- Very faint pencil or gel-pen signatures may need `--threshold` tuning.
- Name must match the printed text (case-insensitive). Initials with dots
  work if printed that way.
- No web UI yet — CLI only. PRs welcome.

## Development

```bash
.venv/bin/pip install pytest
.venv/bin/python -m pytest tests/ -q
```

MIT licensed. Built in India, for every director whose CA says "ASAP".
