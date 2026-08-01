import os
import re
from typing import Dict, Any, Optional

class MultimodalProcessor:
    """
    Ingests media files (images and voice notes) and combines ground-truth CSV metadata
    with local OCR / audio signals.
    """
    def __init__(self, data_dir: str = "dataset"):
        self.data_dir = data_dir
        self.media_dir = os.path.join(data_dir, "media")

    def process_image(self, image_id: str, loader_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Processes an image file using loader metadata (headline, caption, ocr_text) with local PIL/pytesseract fallback.
        """
        if loader_info is None:
            loader_info = {}

        relative_path = loader_info.get('image_path', f"media/{image_id}.jpg")
        full_path = os.path.join(self.data_dir, relative_path) if relative_path else os.path.join(self.media_dir, f"{image_id}.jpg")
        
        # Primary: CSV metadata text (headline, ocr_text, caption)
        extracted_text = (
            str(loader_info.get('ocr_text', '')) or
            str(loader_info.get('headline', '')) or
            str(loader_info.get('caption', ''))
        ).strip()

        # Fallback: Attempt PIL / pytesseract OCR if image file exists and text is missing
        if not extracted_text and os.path.exists(full_path):
            try:
                from PIL import Image
                img = Image.open(full_path)
                try:
                    import pytesseract
                    extracted_text = pytesseract.image_to_string(img).strip()
                except Exception:
                    extracted_text = f"Image poster ID {image_id}"
            except Exception:
                extracted_text = f"Image media ID {image_id}"

        lower_text = extracted_text.lower()
        has_discount_banner = bool(re.search(r'\b(off|discount|%|sale|buy 1 get 1|promo|save)\b', lower_text))
        has_qr_code = bool(re.search(r'\b(scan|qr|upi|paytm|gpay|phonepe)\b', lower_text))
        has_bank_details = bool(re.search(r'\b(bank|account no|ifsc|transfer|verify otp|claim reward)\b', lower_text))

        return {
            'image_id': image_id,
            'extracted_text': extracted_text,
            'has_discount_banner': has_discount_banner,
            'has_qr_code': has_qr_code,
            'has_bank_details': has_bank_details,
            'file_exists': os.path.exists(full_path)
        }

    def process_voice_note(self, vn_id: str, loader_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Processes a voice note audio file using loader metadata (transcript) with local SpeechRecognition fallback.
        """
        if loader_info is None:
            loader_info = {}

        relative_path = loader_info.get('file_path', loader_info.get('voice_note_path', f"media/{vn_id}.mp3"))
        full_path = os.path.join(self.data_dir, relative_path) if relative_path else os.path.join(self.media_dir, f"{vn_id}.mp3")

        # Primary: CSV metadata transcript
        transcript = str(loader_info.get('transcript', '')).strip()
        duration_seconds = float(loader_info.get('duration_sec', loader_info.get('duration_seconds', 0)) or 0)

        # Fallback: Speech recognition if file exists and transcript missing
        if not transcript and os.path.exists(full_path):
            try:
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                with sr.AudioFile(full_path) as source:
                    audio = recognizer.record(source)
                    transcript = recognizer.recognize_google(audio)
            except Exception:
                transcript = f"Voice note transcript ID {vn_id}"

        lower_t = transcript.lower()
        is_urgent_tone = bool(re.search(r'\b(urgent|emergency|asap|immediately|call back|please respond|help)\b', lower_t))

        return {
            'voice_note_id': vn_id,
            'transcript': transcript,
            'is_urgent_tone': is_urgent_tone,
            'duration_seconds': duration_seconds,
            'file_exists': os.path.exists(full_path)
        }
