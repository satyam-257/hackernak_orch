import os
import pandas as pd
from typing import Dict, Any, Optional, List, Tuple

def _norm_id(val: Any) -> str:
    """Normalizes numeric/float/string IDs cleanly, removing trailing .0 if present."""
    if val is None or pd.isna(val):
        return ""
    if isinstance(val, float):
        if val.is_integer():
            return str(int(val))
    s = str(val).strip()
    if s.endswith('.0') and s[:-2].isdigit():
        return s[:-2]
    return s

class DataLoader:
    """
    Loads and builds fast indexed representations and empirical reaction matrices
    for WhatsApp router datasets.
    """
    def __init__(self, data_dir: str = "dataset"):
        self.data_dir = data_dir
        self.messages_df: Optional[pd.DataFrame] = None
        self.sample_messages_df: Optional[pd.DataFrame] = None
        self.users_df: Optional[pd.DataFrame] = None
        self.groups_df: Optional[pd.DataFrame] = None
        self.group_members_df: Optional[pd.DataFrame] = None
        self.business_accounts_df: Optional[pd.DataFrame] = None
        self.user_business_history_df: Optional[pd.DataFrame] = None
        self.message_history_df: Optional[pd.DataFrame] = None
        self.message_events_df: Optional[pd.DataFrame] = None
        self.images_df: Optional[pd.DataFrame] = None
        self.voice_notes_df: Optional[pd.DataFrame] = None
        self.daily_summary_df: Optional[pd.DataFrame] = None

        # Pre-built maps
        self.user_map: Dict[str, Dict[str, Any]] = {}
        self.group_map: Dict[str, Dict[str, Any]] = {}
        self.group_member_map: Dict[Tuple[str, str], Dict[str, Any]] = {}
        self.business_map: Dict[str, Dict[str, Any]] = {}
        self.user_business_map: Dict[Tuple[str, str], Dict[str, Any]] = {}
        self.message_history_by_id: Dict[str, Dict[str, Any]] = {}
        self.message_events_by_id: Dict[str, List[Dict[str, Any]]] = {}
        self.images_map: Dict[str, Dict[str, Any]] = {}
        self.voice_notes_map: Dict[str, Dict[str, Any]] = {}
        self.daily_summary_map: Dict[str, Dict[str, Any]] = {}

        # High-performance inverted indices O(1)
        self.history_by_user_business: Dict[Tuple[str, str], List[str]] = {}
        self.history_by_user_sender: Dict[Tuple[str, str], List[str]] = {}
        self.history_by_user_group: Dict[Tuple[str, str], List[str]] = {}
        
        # Empirical Crowd Metrics
        self.global_sender_reports: Dict[str, int] = {}
        self.global_business_reports: Dict[str, int] = {}

    def load_all(self):
        """Loads all CSV files from data_dir and builds indexing structures."""
        self.messages_df = self._read_csv("messages.csv")
        self.sample_messages_df = self._read_csv("sample_messages.csv")
        self.users_df = self._read_csv("users.csv")
        self.groups_df = self._read_csv("groups.csv")
        self.group_members_df = self._read_csv("group_members.csv")
        self.business_accounts_df = self._read_csv("business_accounts.csv")
        self.user_business_history_df = self._read_csv("user_business_history.csv")
        self.message_history_df = self._read_csv("message_history.csv")
        self.message_events_df = self._read_csv("message_events.csv")
        self.images_df = self._read_csv("images.csv")
        self.voice_notes_df = self._read_csv("voice_notes.csv")
        self.daily_summary_df = self._read_csv("daily_notification_summary.csv")

        self._build_indices()

    def _read_csv(self, filename: str) -> Optional[pd.DataFrame]:
        filepath = os.path.join(self.data_dir, filename)
        if os.path.exists(filepath):
            try:
                df = pd.read_csv(filepath)
                return df.fillna('')
            except Exception as e:
                print(f"[Warning] Failed to parse {filepath}: {e}")
                return None
        else:
            return None

    def _build_indices(self):
        # Index users
        if self.users_df is not None:
            for _, row in self.users_df.iterrows():
                u_id = _norm_id(row.get('user_id', ''))
                if u_id:
                    self.user_map[u_id] = row.to_dict()

        # Index groups
        if self.groups_df is not None:
            for _, row in self.groups_df.iterrows():
                g_id = _norm_id(row.get('group_id', ''))
                if g_id:
                    self.group_map[g_id] = row.to_dict()

        # Index group members
        if self.group_members_df is not None:
            for _, row in self.group_members_df.iterrows():
                u_id = _norm_id(row.get('user_id', ''))
                g_id = _norm_id(row.get('group_id', ''))
                if u_id and g_id:
                    self.group_member_map[(u_id, g_id)] = row.to_dict()

        # Index business accounts
        if self.business_accounts_df is not None:
            for _, row in self.business_accounts_df.iterrows():
                b_id = _norm_id(row.get('business_id', ''))
                if b_id:
                    self.business_map[b_id] = row.to_dict()

        # Index user business history
        if self.user_business_history_df is not None:
            for _, row in self.user_business_history_df.iterrows():
                u_id = _norm_id(row.get('user_id', ''))
                b_id = _norm_id(row.get('business_id', ''))
                if u_id and b_id:
                    self.user_business_map[(u_id, b_id)] = row.to_dict()

        # Index message history & build inverted indices
        if self.message_history_df is not None:
            for _, row in self.message_history_df.iterrows():
                m_id = _norm_id(row.get('message_id', ''))
                u_id = _norm_id(row.get('user_id', ''))
                b_id = _norm_id(row.get('business_id', ''))
                s_id = _norm_id(row.get('sender_user_id', ''))
                g_id = _norm_id(row.get('group_id', ''))

                if m_id:
                    self.message_history_by_id[m_id] = row.to_dict()
                    if u_id and b_id:
                        self.history_by_user_business.setdefault((u_id, b_id), []).append(m_id)
                    if u_id and s_id:
                        self.history_by_user_sender.setdefault((u_id, s_id), []).append(m_id)
                    if u_id and g_id:
                        self.history_by_user_group.setdefault((u_id, g_id), []).append(m_id)

        # Index message events & calculate global Crowd Reports
        if self.message_events_df is not None:
            for _, row in self.message_events_df.iterrows():
                m_id = _norm_id(row.get('message_id', ''))
                action = str(row.get('action', '')).strip().lower()
                if m_id:
                    if m_id not in self.message_events_by_id:
                        self.message_events_by_id[m_id] = []
                    self.message_events_by_id[m_id].append(row.to_dict())

                    # Aggregate crowd report metrics
                    if action == 'reported':
                        hist = self.message_history_by_id.get(m_id, {})
                        s_id = _norm_id(hist.get('sender_user_id', ''))
                        b_id = _norm_id(hist.get('business_id', ''))
                        if s_id:
                            self.global_sender_reports[s_id] = self.global_sender_reports.get(s_id, 0) + 1
                        if b_id:
                            self.global_business_reports[b_id] = self.global_business_reports.get(b_id, 0) + 1

        # Index images with rich metadata fallback
        if self.images_df is not None:
            for _, row in self.images_df.iterrows():
                img_id = _norm_id(row.get('image_id', ''))
                if img_id:
                    self.images_map[img_id] = row.to_dict()

        # Index voice notes with rich metadata fallback
        if self.voice_notes_df is not None:
            for _, row in self.voice_notes_df.iterrows():
                vn_id = _norm_id(row.get('voice_note_id', ''))
                if vn_id:
                    self.voice_notes_map[vn_id] = row.to_dict()

        # Index daily notification summary
        if self.daily_summary_df is not None:
            for _, row in self.daily_summary_df.iterrows():
                u_id = _norm_id(row.get('user_id', ''))
                if u_id:
                    self.daily_summary_map[u_id] = row.to_dict()
