from typing import Dict, Any, Tuple

class RoutingEngine:
    """
    Hybrid routing engine with multi-signal consensus confidence calibration.
    """
    def __init__(self, data_loader, evidence_retriever):
        self.loader = data_loader
        self.evidence_retriever = evidence_retriever

    def route_message(self, msg: Dict[str, Any], features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes routing rules and returns (action, message_type, reason, confidence, evidence_message_ids).
        """
        message_id = str(msg.get('message_id', '')).strip()
        
        action = 'digest'
        message_type = 'unknown'
        reason = 'Standard message evaluation.'
        confidence = 0.85

        # Signal consensus counters for dynamic confidence calibration
        concordant_signals = 1
        conflicting_signals = 0

        # -------------------------------------------------------------
        # TIER 1: Safety & Scam/Spam Hard Override (Highest Priority)
        # -------------------------------------------------------------
        if features['scam_risk_score'] >= 0.55:
            action = 'mute'
            message_type = 'scam'
            reason = 'High risk scam indicators, unverified domain or suspicious link.'
            concordant_signals += 3 if features['has_suspicious_url'] else 2
            confidence = min(0.98, 0.75 + features['scam_risk_score'] * 0.22)

        elif features['user_biz_opted_out']:
            action = 'mute'
            message_type = 'promotion'
            reason = 'User explicitly opted out of marketing communications from this business.'
            concordant_signals += 3
            confidence = 0.95

        # -------------------------------------------------------------
        # TIER 2: Direct Mention & High Urgency Escalation (NOTIFY)
        # -------------------------------------------------------------
        elif features['is_direct_mention']:
            action = 'notify'
            concordant_signals += 2
            if features['has_urgent_keywords']:
                message_type = 'urgent'
                reason = 'Urgent direct mention requiring immediate attention.'
                confidence = 0.96
            elif features['has_payment_keywords']:
                message_type = 'payment'
                reason = 'Direct mention regarding pending payment or transaction.'
                confidence = 0.93
            else:
                message_type = 'personal'
                reason = 'Direct user mention in conversation.'
                confidence = 0.91

        elif features['conversation_type'] == 'personal':
            if features['has_urgent_keywords']:
                action = 'notify'
                message_type = 'urgent'
                reason = 'Urgent personal message from contact.'
                confidence = 0.94
            elif features['has_payment_keywords']:
                action = 'notify'
                message_type = 'payment'
                reason = 'Personal payment request or confirmation.'
                confidence = 0.92
            elif features['user_overall_reply_rate'] > 0.4 and not features['is_quiet_hours']:
                action = 'notify'
                message_type = 'personal'
                reason = 'High engagement personal chat contact.'
                confidence = 0.89
            else:
                action = 'digest' if not features['is_quiet_hours'] else 'mute'
                message_type = 'personal'
                reason = 'Personal chat during quiet hours or low reply history.'
                confidence = 0.82

        # -------------------------------------------------------------
        # TIER 3: Group Chats (Family, Work, Society, School)
        # -------------------------------------------------------------
        elif features['conversation_type'] == 'group':
            if features['is_muted_group'] and not features['is_direct_mention']:
                action = 'mute'
                concordant_signals += 2
                if features['has_promo_keywords']:
                    message_type = 'promotion'
                elif features['forwarded_count'] > 3:
                    message_type = 'forward'
                else:
                    message_type = 'personal'
                reason = 'Message from explicitly muted group.'
                confidence = 0.93

            elif features['group_type'] == 'family':
                if features['has_urgent_keywords'] or (features['is_direct_mention'] and features['is_sender_group_admin']):
                    action = 'notify'
                    message_type = 'urgent'
                    reason = 'Urgent update or direct mention from family member.'
                    confidence = 0.95
                elif features['is_sender_group_admin'] and not features['is_quiet_hours']:
                    action = 'notify'
                    message_type = 'personal'
                    reason = 'Family group admin communication during active hours.'
                    confidence = 0.90
                elif features['has_event_keywords']:
                    action = 'digest'
                    message_type = 'event'
                    reason = 'Family group event or gathering update.'
                    confidence = 0.88
                elif features['is_quiet_hours']:
                    action = 'digest'
                    message_type = 'greeting' if 'good night' in features['combined_text'].lower() or 'good morning' in features['combined_text'].lower() else 'personal'
                    reason = 'Routine family chat activity during quiet hours.'
                    confidence = 0.86
                else:
                    action = 'digest'
                    message_type = 'personal'
                    reason = 'Routine family chat activity.'
                    confidence = 0.84

            elif features['group_type'] in ['school', 'society', 'work']:
                if features['is_sender_group_admin'] and features['has_payment_keywords']:
                    action = 'notify'
                    message_type = 'payment'
                    reason = 'Payment notice or due reminder from group admin.'
                    confidence = 0.94
                elif features['has_urgent_keywords']:
                    action = 'notify'
                    message_type = 'urgent'
                    reason = 'Urgent notice from admin or community member.'
                    confidence = 0.91
                elif features['has_event_keywords']:
                    action = 'digest'
                    message_type = 'event'
                    reason = 'Notice regarding upcoming meeting or community event.'
                    confidence = 0.87
                else:
                    action = 'digest'
                    message_type = 'business_update' if features['group_type'] == 'work' else 'event'
                    reason = 'Community or workplace notice.'
                    confidence = 0.83

            else:
                # General group
                if features['forwarded_count'] > 5:
                    action = 'mute'
                    message_type = 'forward'
                    reason = 'Frequently forwarded message in general group.'
                    confidence = 0.89
                elif features['has_promo_keywords']:
                    action = 'mute'
                    message_type = 'promotion'
                    reason = 'Promotional content in group chat.'
                    confidence = 0.87
                else:
                    action = 'digest'
                    message_type = 'personal'
                    reason = 'Group message routed to digest.'
                    confidence = 0.80

        # -------------------------------------------------------------
        # TIER 4: Business Accounts
        # -------------------------------------------------------------
        elif features['conversation_type'] == 'business':
            if features['biz_relationship'] in ['active_order', 'payment_pending']:
                if features['has_payment_keywords'] or 'delivery' in features['combined_text'].lower() or 'dispatch' in features['combined_text'].lower():
                    action = 'notify'
                    message_type = 'payment' if features['has_payment_keywords'] else 'business_update'
                    reason = 'Important transactional update for active order/payment.'
                    confidence = 0.95
                else:
                    action = 'digest'
                    message_type = 'business_update'
                    reason = 'Transactional update from active business relationship.'
                    confidence = 0.90
            elif features['has_promo_keywords'] or 'sale' in features['combined_text'].lower():
                if features['user_overall_dismissal_rate'] > 0.5 or features['is_user_fatigued']:
                    action = 'mute'
                    message_type = 'promotion'
                    reason = 'Promotional flyer muted due to user preference or fatigue.'
                    confidence = 0.91
                else:
                    action = 'digest'
                    message_type = 'promotion'
                    reason = 'Promotional offer batched into digest.'
                    confidence = 0.83
            else:
                action = 'digest'
                message_type = 'business_update'
                reason = 'Routine business account communication.'
                confidence = 0.81

        # Adjust for quiet hours & notification fatigue overrides
        if action == 'notify' and features['is_quiet_hours'] and message_type not in ['urgent', 'payment']:
            action = 'digest'
            reason += ' (Downgraded to digest due to user quiet hours).'
            conflicting_signals += 1

        if action == 'notify' and features['is_user_fatigued'] and message_type not in ['urgent']:
            action = 'digest'
            reason += ' (Batched due to daily notification threshold).'
            conflicting_signals += 1

        # Dynamic Signal Consensus Calibration
        if conflicting_signals > 0:
            confidence = max(0.65, confidence - (0.05 * conflicting_signals))

        # Retrieve evidence message IDs
        evidence = self.evidence_retriever.get_evidence(msg, features, action)

        return {
            'message_id': message_id,
            'action': action,
            'message_type': message_type,
            'reason': reason,
            'confidence': round(confidence, 2),
            'evidence_message_ids': evidence
        }
