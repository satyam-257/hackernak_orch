from typing import Dict, Any, List

class EvidenceRetriever:
    """
    High-performance O(1) evidence retriever ranking historical message IDs by action relevance & recency.
    """
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_evidence(self, msg: Dict[str, Any], features: Dict[str, Any], decision_action: str) -> str:
        user_id = features['user_id']
        sender_user_id = features['sender_user_id']
        business_id = features['business_id']
        group_id = features['group_id']
        
        candidate_ids = []

        # 1. Look up history via O(1) inverted indices
        if business_id:
            candidate_ids.extend(self.loader.history_by_user_business.get((user_id, business_id), []))
        if sender_user_id:
            candidate_ids.extend(self.loader.history_by_user_sender.get((user_id, sender_user_id), []))
        if group_id:
            candidate_ids.extend(self.loader.history_by_user_group.get((user_id, group_id), []))

        # Rank candidates by relevance score
        scored_candidates = []
        for m_id in candidate_ids:
            events = self.loader.message_events_by_id.get(m_id, [])
            actions = [e.get('action', '').lower() for e in events]
            
            score = 0.0
            if decision_action == 'mute':
                if any(a in ['reported', 'muted', 'dismissed'] for a in actions):
                    score += 5.0
                if 'reported' in actions:
                    score += 5.0
            elif decision_action == 'notify':
                if any(a in ['replied', 'opened'] for a in actions):
                    score += 5.0
                if 'replied' in actions:
                    score += 3.0
            elif decision_action == 'digest':
                if any(a in ['opened', 'read'] for a in actions):
                    score += 3.0

            scored_candidates.append((score, m_id))

        # Sort descending by relevance score
        scored_candidates.sort(key=lambda x: x[0], reverse=True)

        # Deduplicate while selecting top evidence IDs
        seen = set()
        selected = []
        for score, m_id in scored_candidates:
            if m_id not in seen:
                seen.add(m_id)
                selected.append(m_id)
            if len(selected) >= 3:
                break

        return ";".join(selected) if selected else "none"
