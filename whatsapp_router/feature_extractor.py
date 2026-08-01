import re
from datetime import datetime
from typing import Dict, Any, List

class FeatureExtractor:
    """
    Extracts numerical, categorical, and heuristic signals for incoming messages.
    """
    def __init__(self, data_loader):
        self.loader = data_loader

    def extract_features(self, msg: Dict[str, Any], multimodal_info: Dict[str, Any]) -> Dict[str, Any]:
        user_id = str(msg.get('user_id', ''))
        conversation_type = str(msg.get('conversation_type', '')).lower()
        group_id = str(msg.get('group_id', ''))
        business_id = str(msg.get('business_id', ''))
        sender_user_id = str(msg.get('sender_user_id', ''))
        created_at_str = str(msg.get('created_at', ''))
        raw_text = str(msg.get('message_text', ''))
        media_type = str(msg.get('media_type', '')).lower()
        media_id = str(msg.get('media_id', ''))
        forwarded_count = int(msg.get('forwarded_count', 0) or 0)

        # Merge text with OCR or voice transcript
        combined_text = raw_text
        if media_type == 'image' and multimodal_info.get('extracted_text'):
            combined_text += " " + multimodal_info['extracted_text']
        elif media_type == 'voice' and multimodal_info.get('transcript'):
            combined_text += " " + multimodal_info['transcript']

        lower_text = combined_text.lower()

        # 1. User profile features
        user_info = self.loader.user_map.get(user_id, {})
        is_quiet_hours = self._check_quiet_hours(created_at_str, user_info)
        user_overall_reply_rate = float(user_info.get('reply_rate', 0.5) or 0.5)
        user_overall_dismissal_rate = float(user_info.get('dismissal_rate', 0.2) or 0.2)
        user_name = str(user_info.get('name', '')).lower()

        # 2. Group context features
        group_info = self.loader.group_map.get(group_id, {})
        group_type = str(group_info.get('group_type', '')).lower()
        admin_ids = [str(x) for x in group_info.get('admin_user_ids', '').split(';') if x]

        group_member_info = self.loader.group_member_map.get((user_id, group_id), {})
        is_muted_group = bool(group_member_info.get('is_muted', False) or (str(group_member_info.get('mute_state', '')).lower() == 'muted'))
        is_sender_group_admin = sender_user_id in admin_ids or str(group_member_info.get('role', '')).lower() == 'admin'
        member_reply_rate = float(group_member_info.get('reply_rate', user_overall_reply_rate) or user_overall_reply_rate)

        # 3. Business context features
        biz_info = self.loader.business_map.get(business_id, {})
        is_biz_verified = bool(biz_info.get('is_verified', False))
        biz_domain_match = bool(biz_info.get('domain_matched', True))
        biz_reports = int(biz_info.get('report_count', 0) or 0)
        biz_account_age_days = int(biz_info.get('account_age_days', 365) or 365)

        user_biz_info = self.loader.user_business_map.get((user_id, business_id), {})
        biz_relationship = str(user_biz_info.get('relationship_type', 'none')).lower()
        user_biz_opted_out = (biz_relationship == 'opted_out') or bool(user_biz_info.get('opted_out', False))

        # 4. Content signals
        is_direct_mention = bool(
            (user_id and f"@{user_id}" in combined_text) or
            (user_name and len(user_name) > 2 and user_name in lower_text) or
            ("direct mention" in lower_text)
        )

        has_payment_keywords = bool(re.search(r'\b(upi|pay|payment|due|bill|fee|tuition|rent|invoice|receipt|gpay|paytm)\b', lower_text))
        has_urgent_keywords = bool(re.search(r'\b(urgent|emergency|asap|immediately|alert|attention|help|critical|hospital)\b', lower_text))
        has_event_keywords = bool(re.search(r'\b(event|invitation|meeting|party|webinar|schedule|tomorrow at|today at|rsvp)\b', lower_text))
        has_promo_keywords = bool(re.search(r'\b(discount|off\b|sale|limited offer|buy now|promo|deal|cashback|coupon|voucher)\b', lower_text)) or multimodal_info.get('has_discount_banner', False)
        has_scam_keywords = bool(re.search(r'\b(win money|claim prize|lottery|crypto|verify otp|send otp|account suspended|bank detail|unusual activity|click link)\b', lower_text)) or multimodal_info.get('has_bank_details', False)
        
        has_suspicious_url = bool(re.search(r'(bit\.ly|tinyurl\.com|t\.me|cutt\.ly|free-reward|claim-now|\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', lower_text))

        # Scam risk score calculation
        scam_risk_score = 0.0
        if has_scam_keywords:
            scam_risk_score += 0.4
        if has_suspicious_url:
            scam_risk_score += 0.35
        if business_id and not is_biz_verified:
            scam_risk_score += 0.2
        if business_id and not biz_domain_match:
            scam_risk_score += 0.25
        if biz_reports > 5:
            scam_risk_score += 0.3
        if forwarded_count > 10 and has_promo_keywords:
            scam_risk_score += 0.15

        scam_risk_score = min(1.0, scam_risk_score)

        # 5. Daily fatigue features
        daily_info = self.loader.daily_summary_map.get(user_id, {})
        daily_count = int(daily_info.get('notification_count', 0) or 0)
        daily_threshold = int(daily_info.get('fatigue_threshold', 25) or 25)
        is_user_fatigued = daily_count >= daily_threshold

        return {
            'user_id': user_id,
            'conversation_type': conversation_type,
            'group_id': group_id,
            'business_id': business_id,
            'sender_user_id': sender_user_id,
            'created_at': created_at_str,
            'combined_text': combined_text,
            'media_type': media_type,
            'forwarded_count': forwarded_count,
            'is_quiet_hours': is_quiet_hours,
            'user_overall_reply_rate': user_overall_reply_rate,
            'user_overall_dismissal_rate': user_overall_dismissal_rate,
            'group_type': group_type,
            'is_muted_group': is_muted_group,
            'is_sender_group_admin': is_sender_group_admin,
            'member_reply_rate': member_reply_rate,
            'is_biz_verified': is_biz_verified,
            'biz_relationship': biz_relationship,
            'user_biz_opted_out': user_biz_opted_out,
            'is_direct_mention': is_direct_mention,
            'has_payment_keywords': has_payment_keywords,
            'has_urgent_keywords': has_urgent_keywords,
            'has_event_keywords': has_event_keywords,
            'has_promo_keywords': has_promo_keywords,
            'has_scam_keywords': has_scam_keywords,
            'has_suspicious_url': has_suspicious_url,
            'scam_risk_score': scam_risk_score,
            'is_user_fatigued': is_user_fatigued,
            'daily_count': daily_count
        }

    def _check_quiet_hours(self, created_at_str: str, user_info: Dict[str, Any]) -> bool:
        if not created_at_str or not user_info:
            return False
        quiet_start = user_info.get('quiet_hours_start', '')
        quiet_end = user_info.get('quiet_hours_end', '')
        if not quiet_start or not quiet_end:
            return False
        try:
            # Parse timestamp hour
            dt = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
            hour = dt.hour
            s_hour = int(str(quiet_start).split(':')[0])
            e_hour = int(str(quiet_end).split(':')[0])

            if s_hour > e_hour: # Overnight, e.g. 22:00 to 07:00
                return hour >= s_hour or hour < e_hour
            else:
                return s_hour <= hour < e_hour
        except Exception:
            return False
