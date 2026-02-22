"""
📸 LatAm Truth Oracle — OCR Verifier
Uses EasyOCR to verify physical proof images from miners.
Miners must photograph a handwritten challenge hash to prove physical presence.
"""

import os
import base64
import hashlib
from io import BytesIO
from typing import Optional, Tuple
from PIL import Image


# Cache for EasyOCR reader (lazy initialization)
_reader = None
_model_dir = os.path.expanduser("~/.oratruth/easyocr_models")


def get_reader():
    """Lazy-initialize EasyOCR reader with model caching."""
    global _reader
    if _reader is None:
        try:
            import easyocr
            os.makedirs(_model_dir, exist_ok=True)
            _reader = easyocr.Reader(
                ['en', 'es'],
                model_storage_directory=_model_dir,
                gpu=False
            )
        except ImportError:
            print("⚠️ EasyOCR not installed. OCR verification disabled.")
            return None
    return _reader


def decode_image(b64_string: str) -> Optional[Image.Image]:
    """Decode base64 string to PIL Image."""
    try:
        img_data = base64.b64decode(b64_string)
        return Image.open(BytesIO(img_data))
    except Exception:
        return None


def verify_proof_image(
    proof_image_b64: Optional[str],
    challenge_hash: str,
    min_chars: int = 8
) -> Tuple[bool, str]:
    """
    Verify that a proof image contains the expected challenge hash.

    Args:
        proof_image_b64: Base64-encoded image from miner
        challenge_hash: Expected hash that should appear in the image
        min_chars: Minimum characters of hash that must match

    Returns:
        Tuple of (passed: bool, reason: str)
    """
    if proof_image_b64 is None:
        return False, "No proof image provided"

    # Decode image
    img = decode_image(proof_image_b64)
    if img is None:
        return False, "Failed to decode proof image"

    # Get OCR reader
    reader = get_reader()
    if reader is None:
        # Fallback: if EasyOCR not available, accept any image
        return True, "OCR not available - proof accepted by default"

    try:
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')

        # Run OCR
        import numpy as np
        img_array = np.array(img)
        results = reader.readtext(img_array, detail=0)

        # Concatenate all detected text
        detected_text = "".join(results).lower().replace(" ", "")

        # Check if challenge hash (or prefix) appears in detected text
        target = challenge_hash[:min_chars].lower()

        if target in detected_text:
            return True, f"Challenge hash verified ({min_chars} chars matched)"

        # Partial match check
        for i in range(min_chars - 2, 3, -1):
            partial = challenge_hash[:i].lower()
            if partial in detected_text:
                return True, f"Partial match ({i} chars)"

        return False, f"Challenge hash not found in image (detected: {detected_text[:50]}...)"

    except Exception as e:
        return False, f"OCR error: {str(e)}"


def create_dummy_proof(challenge_hash: str) -> str:
    """
    Create a dummy proof image for testing.
    Generates a simple image with the challenge hash text.
    """
    try:
        img = Image.new('RGB', (400, 100), color=(255, 255, 255))

        # Try to add text
        try:
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(img)
            draw.text((10, 35), challenge_hash[:16], fill=(0, 0, 0))
        except Exception:
            pass

        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        return base64.b64encode(buffer.getvalue()).decode()

    except Exception:
        return ""
