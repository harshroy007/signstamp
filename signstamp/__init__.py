"""SignStamp: paper signature -> transparent stamp -> signed PDF."""
__version__ = "0.1.0"
from .extract import extract_signature
from .stamp import stamp_pdf, find_name_spots
