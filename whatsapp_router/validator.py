from typing import Dict, Any, List

class OutputValidator:
    """
    Ensures predictions strictly satisfy schema bounds, enum values, and formatting rules.
    """
    ALLOWED_ACTIONS = {'notify', 'digest', 'mute'}
    ALLOWED_MESSAGE_TYPES = {
        'personal', 'urgent', 'event', 'payment', 'business_update',
        'promotion', 'greeting', 'forward', 'spam', 'scam', 'unknown'
    }

    def validate_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        cleaned = dict(row)

        # 1. Action validation
        action = str(cleaned.get('action', '')).strip().lower()
        if action not in self.ALLOWED_ACTIONS:
            action = 'digest'
        cleaned['action'] = action

        # 2. Message Type validation
        m_type = str(cleaned.get('message_type', '')).strip().lower()
        if m_type not in self.ALLOWED_MESSAGE_TYPES:
            m_type = 'unknown'
        cleaned['message_type'] = m_type

        # 3. Reason validation
        reason = str(cleaned.get('reason', '')).strip()
        if not reason:
            reason = f"Routing decision for {cleaned['action']} based on message context."
        cleaned['reason'] = reason

        # 4. Confidence validation
        try:
            conf = float(cleaned.get('confidence', 0.8))
            conf = max(0.0, min(1.0, conf))
        except (ValueError, TypeError):
            conf = 0.8
        cleaned['confidence'] = round(conf, 2)

        # 5. Evidence Message IDs validation
        ev = str(cleaned.get('evidence_message_ids', '')).strip()
        if not ev or ev.lower() in ['', 'null', 'nan', 'none']:
            cleaned['evidence_message_ids'] = 'none'
        else:
            # Ensure valid semicolon structure
            parts = [p.strip() for p in ev.split(';') if p.strip()]
            cleaned['evidence_message_ids'] = ';'.join(parts) if parts else 'none'

        return cleaned

    def validate_all(self, predictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [self.validate_row(p) for p in predictions]
