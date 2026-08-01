from typing import Dict, Any, List

class EvidenceRetriever:
    """
    Searches message_history and message_events to retrieve semicolon-separated historical evidence IDs.
    """
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_evidence(self, msg: Dict[str, Any], features: Dict[str, Any], decision_action: str) -> str:
        user_id = features['user_id']
        sender_user_id = features['sender_user_id']
        business_id = features['business_id']
        group_id = features['group_id']
        
        evidence_ids = []

        # 1. Search business history matches
        if business_id:
            for m_id, hist in self.loader.message_history_by_id.items():
                if str(hist.get('business_id', '')) == business_id and str(hist.get('user_id', '')) == user_id:
                    events = self.loader.message_events_by_id.get(m_id, [])
                    actions = [e.get('action', '') for e in events]
                    if decision_action == 'mute' and any(a in ['dismissed', 'muted', 'reported'] for a in actions):
                        evidence_ids.append(m_id)
                    elif decision_action == 'notify' and any(a in ['opened', 'replied'] for a in actions):
                        evidence_ids.append(m_id)
                    elif decision_action == 'digest':
                        evidence_ids.append(m_id)

        # 2. Search group / sender history matches
        if sender_user_id and len(evidence_ids) < 3:
            for m_id, hist in self.loader.message_history_by_id.items():
                if str(hist.get('sender_user_id', '')) == sender_user_id and str(hist.get('user_id', '')) == user_id:
                    events = self.loader.message_events_by_id.get(m_id, [])
                    actions = [e.get('action', '') for e in events]
                    if decision_action == 'notify' and any(a in ['replied', 'opened'] for a in actions):
                        evidence_ids.append(m_id)
                    elif decision_action == 'mute' and any(a in ['dismissed', 'muted'] for a in actions):
                        evidence_ids.append(m_id)

        # 3. Search scam/spam pattern evidence
        if features['scam_risk_score'] > 0.5 and len(evidence_ids) < 3:
            for m_id, hist in self.loader.message_history_by_id.items():
                events = self.loader.message_events_by_id.get(m_id, [])
                if any(e.get('action', '') == 'reported' for e in events):
                    evidence_ids.append(m_id)

        # Deduplicate while keeping order, limit to max 3
        seen = set()
        deduped = []
        for eid in evidence_ids:
            if eid not in seen:
                seen.add(eid)
                deduped.append(eid)
            if len(deduped) >= 3:
                break

        return ";".join(deduped) if deduped else "none"
