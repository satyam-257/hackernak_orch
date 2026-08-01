import os
import pandas as pd
from typing import Dict, Any, Optional

class DataLoader:
    """
    Loads and builds indexed representations of WhatsApp router datasets.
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

        # Pre-built indices
        self.user_map: Dict[str, Dict[str, Any]] = {}
        self.group_map: Dict[str, Dict[str, Any]] = {}
        self.group_member_map: Dict[tuple, Dict[str, Any]] = {}
        self.business_map: Dict[str, Dict[str, Any]] = {}
        self.user_business_map: Dict[tuple, Dict[str, Any]] = {}
        self.message_history_by_id: Dict[str, Dict[str, Any]] = {}
        self.message_events_by_id: Dict[str, list] = {}
        self.images_map: Dict[str, str] = {}
        self.voice_notes_map: Dict[str, str] = {}
        self.daily_summary_map: Dict[str, Dict[str, Any]] = {}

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
                # Ensure empty string fill for NaN text columns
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
                u_id = str(row.get('user_id', ''))
                if u_id:
                    self.user_map[u_id] = row.to_dict()

        # Index groups
        if self.groups_df is not None:
            for _, row in self.groups_df.iterrows():
                g_id = str(row.get('group_id', ''))
                if g_id:
                    self.group_map[g_id] = row.to_dict()

        # Index group members
        if self.group_members_df is not None:
            for _, row in self.group_members_df.iterrows():
                u_id = str(row.get('user_id', ''))
                g_id = str(row.get('group_id', ''))
                if u_id and g_id:
                    self.group_member_map[(u_id, g_id)] = row.to_dict()

        # Index business accounts
        if self.business_accounts_df is not None:
            for _, row in self.business_accounts_df.iterrows():
                b_id = str(row.get('business_id', ''))
                if b_id:
                    self.business_map[b_id] = row.to_dict()

        # Index user business history
        if self.user_business_history_df is not None:
            for _, row in self.user_business_history_df.iterrows():
                u_id = str(row.get('user_id', ''))
                b_id = str(row.get('business_id', ''))
                if u_id and b_id:
                    self.user_business_map[(u_id, b_id)] = row.to_dict()

        # Index message history
        if self.message_history_df is not None:
            for _, row in self.message_history_df.iterrows():
                m_id = str(row.get('message_id', ''))
                if m_id:
                    self.message_history_by_id[m_id] = row.to_dict()

        # Index message events
        if self.message_events_df is not None:
            for _, row in self.message_events_df.iterrows():
                m_id = str(row.get('message_id', ''))
                if m_id:
                    if m_id not in self.message_events_by_id:
                        self.message_events_by_id[m_id] = []
                    self.message_events_by_id[m_id].append(row.to_dict())

        # Index images
        if self.images_df is not None:
            for _, row in self.images_df.iterrows():
                img_id = str(row.get('image_id', ''))
                img_path = str(row.get('image_path', ''))
                if img_id:
                    self.images_map[img_id] = img_path

        # Index voice notes
        if self.voice_notes_df is not None:
            for _, row in self.voice_notes_df.iterrows():
                vn_id = str(row.get('voice_note_id', ''))
                vn_path = str(row.get('file_path', row.get('voice_note_path', '')))
                if vn_id:
                    self.voice_notes_map[vn_id] = vn_path

        # Index daily notification summary
        if self.daily_summary_df is not None:
            for _, row in self.daily_summary_df.iterrows():
                u_id = str(row.get('user_id', ''))
                if u_id:
                    self.daily_summary_map[u_id] = row.to_dict()
