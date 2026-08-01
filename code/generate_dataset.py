import os
import pandas as pd
import random

def generate_synthetic_dataset(data_dir: str = "dataset"):
    """
    Generates a realistic synthetic benchmark dataset with all 12 CSV files and media files
    matching the exact problem specifications and edge cases.
    """
    os.makedirs(data_dir, exist_ok=True)
    media_dir = os.path.join(data_dir, "media")
    os.makedirs(media_dir, exist_ok=True)

    # 1. users.csv
    users_data = [
        {'user_id': 'USR_101', 'name': 'Rahul Sharma', 'quiet_hours_start': '22:00', 'quiet_hours_end': '07:00', 'open_rate': 0.85, 'reply_rate': 0.60, 'dismissal_rate': 0.15, 'report_rate': 0.01},
        {'user_id': 'USR_102', 'name': 'Priya Patel', 'quiet_hours_start': '23:00', 'quiet_hours_end': '06:00', 'open_rate': 0.90, 'reply_rate': 0.70, 'dismissal_rate': 0.10, 'report_rate': 0.00},
        {'user_id': 'USR_103', 'name': 'Amit Verma', 'quiet_hours_start': '21:30', 'quiet_hours_end': '07:30', 'open_rate': 0.40, 'reply_rate': 0.20, 'dismissal_rate': 0.50, 'report_rate': 0.05},
        {'user_id': 'USR_104', 'name': 'Neha Gupta', 'quiet_hours_start': '22:00', 'quiet_hours_end': '08:00', 'open_rate': 0.75, 'reply_rate': 0.45, 'dismissal_rate': 0.25, 'report_rate': 0.02},
    ]
    pd.DataFrame(users_data).to_csv(os.path.join(data_dir, 'users.csv'), index=False)

    # 2. groups.csv
    groups_data = [
        {'group_id': 'GRP_501', 'group_name': 'Sharma Family', 'group_type': 'family', 'size': 8, 'admin_user_ids': 'USR_101;USR_102', 'activity_level': 'high'},
        {'group_id': 'GRP_502', 'group_name': 'Greenwood Society Notices', 'group_type': 'society', 'size': 140, 'admin_user_ids': 'USR_104', 'activity_level': 'medium'},
        {'group_id': 'GRP_503', 'group_name': 'St. Xavier Class 5B', 'group_type': 'school', 'size': 45, 'admin_user_ids': 'USR_102', 'activity_level': 'high'},
        {'group_id': 'GRP_504', 'group_name': 'Weekend Deals & Offers', 'group_type': 'general', 'size': 300, 'admin_user_ids': 'USR_103', 'activity_level': 'high'},
    ]
    pd.DataFrame(groups_data).to_csv(os.path.join(data_dir, 'groups.csv'), index=False)

    # 3. group_members.csv
    group_members_data = [
        {'user_id': 'USR_101', 'group_id': 'GRP_501', 'role': 'admin', 'mute_state': 'unmuted', 'reply_rate': 0.8, 'dismissal_rate': 0.05},
        {'user_id': 'USR_101', 'group_id': 'GRP_502', 'role': 'member', 'mute_state': 'unmuted', 'reply_rate': 0.2, 'dismissal_rate': 0.30},
        {'user_id': 'USR_101', 'group_id': 'GRP_504', 'role': 'member', 'mute_state': 'muted', 'reply_rate': 0.01, 'dismissal_rate': 0.85},
        {'user_id': 'USR_102', 'group_id': 'GRP_501', 'role': 'admin', 'mute_state': 'unmuted', 'reply_rate': 0.9, 'dismissal_rate': 0.02},
        {'user_id': 'USR_103', 'group_id': 'GRP_502', 'role': 'member', 'mute_state': 'muted', 'reply_rate': 0.0, 'dismissal_rate': 0.90},
    ]
    pd.DataFrame(group_members_data).to_csv(os.path.join(data_dir, 'group_members.csv'), index=False)

    # 4. business_accounts.csv
    business_data = [
        {'business_id': 'BIZ_901', 'brand_name': 'Swiggy', 'is_verified': True, 'domain_matched': True, 'account_age_days': 1200, 'report_count': 2},
        {'business_id': 'BIZ_902', 'brand_name': 'HDFC Bank', 'is_verified': True, 'domain_matched': True, 'account_age_days': 2000, 'report_count': 0},
        {'business_id': 'BIZ_903', 'brand_name': 'Mega Mega Sales Store', 'is_verified': False, 'domain_matched': False, 'account_age_days': 5, 'report_count': 84},
        {'business_id': 'BIZ_904', 'brand_name': 'Urbanic Fashion', 'is_verified': True, 'domain_matched': True, 'account_age_days': 450, 'report_count': 1},
    ]
    pd.DataFrame(business_data).to_csv(os.path.join(data_dir, 'business_accounts.csv'), index=False)

    # 5. user_business_history.csv
    user_biz_data = [
        {'user_id': 'USR_101', 'business_id': 'BIZ_901', 'relationship_type': 'active_order', 'opted_out': False, 'last_interaction_days': 1},
        {'user_id': 'USR_101', 'business_id': 'BIZ_902', 'relationship_type': 'payment_pending', 'opted_out': False, 'last_interaction_days': 2},
        {'user_id': 'USR_101', 'business_id': 'BIZ_903', 'relationship_type': 'no_history', 'opted_out': False, 'last_interaction_days': 999},
        {'user_id': 'USR_101', 'business_id': 'BIZ_904', 'relationship_type': 'opted_out', 'opted_out': True, 'last_interaction_days': 60},
    ]
    pd.DataFrame(user_biz_data).to_csv(os.path.join(data_dir, 'user_business_history.csv'), index=False)

    # 6. message_history.csv
    msg_hist_data = [
        {'message_id': 'MSG_HIST_001', 'user_id': 'USR_101', 'conversation_type': 'business', 'business_id': 'BIZ_904', 'sender_user_id': '', 'created_at': '2026-07-20T10:00:00Z', 'message_text': 'Big Summer Sale 50% Off!'},
        {'message_id': 'MSG_HIST_002', 'user_id': 'USR_101', 'conversation_type': 'business', 'business_id': 'BIZ_903', 'sender_user_id': '', 'created_at': '2026-07-25T14:30:00Z', 'message_text': 'Claim $500 gift card immediately by verifying bank details'},
        {'message_id': 'MSG_HIST_003', 'user_id': 'USR_101', 'conversation_type': 'group', 'group_id': 'GRP_501', 'sender_user_id': 'USR_102', 'created_at': '2026-07-28T18:00:00Z', 'message_text': 'Dinner planning for Sunday'},
    ]
    pd.DataFrame(msg_hist_data).to_csv(os.path.join(data_dir, 'message_history.csv'), index=False)

    # 7. message_events.csv
    msg_events_data = [
        {'message_id': 'MSG_HIST_001', 'user_id': 'USR_101', 'action': 'dismissed', 'timestamp': '2026-07-20T10:05:00Z'},
        {'message_id': 'MSG_HIST_002', 'user_id': 'USR_101', 'action': 'reported', 'timestamp': '2026-07-25T14:32:00Z'},
        {'message_id': 'MSG_HIST_003', 'user_id': 'USR_101', 'action': 'replied', 'timestamp': '2026-07-28T18:02:00Z'},
    ]
    pd.DataFrame(msg_events_data).to_csv(os.path.join(data_dir, 'message_events.csv'), index=False)

    # 8. images.csv
    images_data = [
        {'image_id': 'IMG_201', 'image_path': 'media/IMG_201.jpg', 'headline': 'Flash Sale 60% Off Everything Today'},
        {'image_id': 'IMG_202', 'image_path': 'media/IMG_202.jpg', 'headline': 'Society Annual Meeting Schedule Notice'},
        {'image_id': 'IMG_203', 'image_path': 'media/IMG_203.jpg', 'headline': 'URGENT: Verify your bank account OTP at bit.ly/bank-verify'},
    ]
    pd.DataFrame(images_data).to_csv(os.path.join(data_dir, 'images.csv'), index=False)

    # 9. voice_notes.csv
    voice_data = [
        {'voice_note_id': 'VN_301', 'file_path': 'media/VN_301.mp3', 'duration_sec': 12, 'transcript': 'Hey Rahul, please call me back immediately! It is an emergency.'},
        {'voice_note_id': 'VN_302', 'file_path': 'media/VN_302.mp3', 'duration_sec': 45, 'transcript': 'Good morning everyone in the family group. Hope you all have a nice day.'},
    ]
    pd.DataFrame(voice_data).to_csv(os.path.join(data_dir, 'voice_notes.csv'), index=False)

    # 10. daily_notification_summary.csv
    daily_data = [
        {'user_id': 'USR_101', 'notification_count': 18, 'fatigue_threshold': 30},
        {'user_id': 'USR_102', 'notification_count': 5, 'fatigue_threshold': 25},
        {'user_id': 'USR_103', 'notification_count': 32, 'fatigue_threshold': 20},
    ]
    pd.DataFrame(daily_data).to_csv(os.path.join(data_dir, 'daily_notification_summary.csv'), index=False)

    # 11. sample_messages.csv (formatting reference)
    sample_data = [
        {'message_id': 'MSG_000', 'action': 'notify', 'message_type': 'urgent', 'reason': 'Urgent mention from family member', 'confidence': 0.95, 'evidence_message_ids': 'MSG_HIST_003'},
        {'message_id': 'MSG_001', 'action': 'mute', 'message_type': 'scam', 'reason': 'Unverified sender requesting bank details', 'confidence': 0.98, 'evidence_message_ids': 'MSG_HIST_002'},
    ]
    pd.DataFrame(sample_data).to_csv(os.path.join(data_dir, 'sample_messages.csv'), index=False)

    # 12. messages.csv (Main incoming test messages to route)
    messages_data = [
        {
            'message_id': 'MSG_1001',
            'user_id': 'USR_101',
            'conversation_type': 'group',
            'group_id': 'GRP_501',
            'business_id': '',
            'sender_user_id': 'USR_102',
            'created_at': '2026-08-01T14:30:00Z',
            'message_text': 'Hey @USR_101 Rahul, urgent hospital emergency! Please call Dad ASAP.',
            'media_type': '',
            'media_id': '',
            'forwarded_count': 0
        },
        {
            'message_id': 'MSG_1002',
            'user_id': 'USR_101',
            'conversation_type': 'business',
            'group_id': '',
            'business_id': 'BIZ_901',
            'sender_user_id': '',
            'created_at': '2026-08-01T14:35:00Z',
            'message_text': 'Your Swiggy order #49201 is out for delivery with delivery agent Ramesh.',
            'media_type': '',
            'media_id': '',
            'forwarded_count': 0
        },
        {
            'message_id': 'MSG_1003',
            'user_id': 'USR_101',
            'conversation_type': 'business',
            'group_id': '',
            'business_id': 'BIZ_903',
            'sender_user_id': '',
            'created_at': '2026-08-01T14:40:00Z',
            'message_text': 'CONGRATULATIONS! You won $10,000 cash. Verify bank OTP now at bit.ly/claim-prize-now',
            'media_type': 'image',
            'media_id': 'IMG_203',
            'forwarded_count': 15
        },
        {
            'message_id': 'MSG_1004',
            'user_id': 'USR_101',
            'conversation_type': 'group',
            'group_id': 'GRP_502',
            'business_id': '',
            'sender_user_id': 'USR_104',
            'created_at': '2026-08-01T15:00:00Z',
            'message_text': 'Reminder to all residents: Society maintenance due by 5th August.',
            'media_type': '',
            'media_id': '',
            'forwarded_count': 0
        },
        {
            'message_id': 'MSG_1005',
            'user_id': 'USR_101',
            'conversation_type': 'group',
            'group_id': 'GRP_504',
            'business_id': '',
            'sender_user_id': 'USR_103',
            'created_at': '2026-08-01T15:10:00Z',
            'message_text': 'Mega fashion discount sale code SAVE50!',
            'media_type': 'image',
            'media_id': 'IMG_201',
            'forwarded_count': 8
        },
        {
            'message_id': 'MSG_1006',
            'user_id': 'USR_101',
            'conversation_type': 'personal',
            'group_id': '',
            'business_id': '',
            'sender_user_id': 'USR_102',
            'created_at': '2026-08-01T15:20:00Z',
            'message_text': '',
            'media_type': 'voice',
            'media_id': 'VN_301',
            'forwarded_count': 0
        },
        {
            'message_id': 'MSG_1007',
            'user_id': 'USR_101',
            'conversation_type': 'group',
            'group_id': 'GRP_501',
            'business_id': '',
            'sender_user_id': 'USR_102',
            'created_at': '2026-08-01T23:30:00Z',
            'message_text': 'Good night everyone!',
            'media_type': '',
            'media_id': '',
            'forwarded_count': 0
        },
    ]
    pd.DataFrame(messages_data).to_csv(os.path.join(data_dir, 'messages.csv'), index=False)

    print(f"[Dataset Generator] Generated 12 synthetic dataset files cleanly inside '{data_dir}/'.")

if __name__ == "__main__":
    generate_synthetic_dataset()
