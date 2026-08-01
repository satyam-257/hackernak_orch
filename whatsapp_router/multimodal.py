import os
import re
from typing import Dict, Any, Optional

class MultimodalProcessor:
    """
    Ingests media files (images and voice notes) and extracts text, intent, and signals.
    """
    def __init__(self, data_dir: str = "dataset"):
        self.data_dir = data_dir
        self.media_dir = os.path.join(data_dir, "media")

    def process_image(self, image_id: str, relative_path: str = "") -> Dict[str, Any]:
        """
        Processes an image file, extracting text (OCR) and visual signals.
        """
        full_path = os.path.join(self.data_dir, relative_path) if relative_path else os.path.join(self.media_dir, f"{image_id}.jpg")
        
        extracted_text = ""
        has_qr_code = False
        has_discount_banner = False
        has_bank_details = False

        # Attempt PIL / pytesseract OCR if image exists
        if os.path.exists(full_path):
            try:
                from PIL import Image
                img = Image.open(full_path)
                try:
                    import pytesseract
                    extracted_text = pytesseract.image_to_string(img).strip()
                except Exception:
                    # Fallback text extraction or image dimensions check
                    extracted_text = f"Image poster ID {image_id}"
            except Exception as e:
                extracted_text = f"Image media ID {image_id}"
        else:
            extracted_text = ""

        lower_text = extracted_text.lower()
        if any(k in lower_text for k in ['off', 'discount', '%', 'sale', 'buy 1 get 1', 'promo']):
            has_discount_banner = True
        if any(k in lower_text for k in ['scan', 'qr', 'upi', 'paytm', 'gpay']):
            has_qr_code = True
        if any(k in lower_text for k in ['bank', 'account no', 'ifsc', 'transfer']):
            has_bank_details = True

        return {
            'image_id': image_id,
            'extracted_text': extracted_text,
            'has_discount_banner': has_discount_banner,
            'has_qr_code': has_qr_code,
            'has_bank_details': has_bank_details,
            'file_exists': os.path.exists(full_path)
        }

    def process_voice_note(self, vn_id: str, relative_path: str = "") -> Dict[str, Any]:
        """
        Processes a voice note audio file, extracting audio transcription and metadata.
        """
        full_path = os.path.join(self.data_dir, relative_path) if relative_path else os.path.join(self.media_dir, f"{vn_id}.mp3")

        transcript = ""
        is_urgent_tone = False
        duration_seconds = 0

        if os.path.exists(full_path):
            try:
                # Attempt whisper or speech_recognition if available
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                with sr.AudioFile(full_path) as source:
                    audio = recognizer.record(source)
                    transcript = recognizer.recognize_google(audio)
            except Exception:
                transcript = f"Voice note transcript ID {vn_id}"
        else:
            transcript = ""

        lower_t = transcript.lower()
        if any(k in lower_t for k in ['urgent', 'emergency', 'asap', 'immediately', 'call back', 'please respond']):
            is_urgent_tone = True

        return {
            'voice_note_id': vn_id,
            'transcript': transcript,
            'is_urgent_tone': is_urgent_tone,
            'duration_seconds': duration_seconds,
            'file_exists': os.path.exists(full_path)
        }
