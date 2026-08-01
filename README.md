# WhatsApp AI-Powered Multimodal Message Notification Router

An intelligent, personalized notification routing system built for WhatsApp to process incoming multimodal messages (text, image posters/screenshots, and audio voice notes) and route them to `notify`, `digest`, or `mute`.

---

## Key Features

1. **Personalized Routing Engine**:
   - Evaluates receiving user's quiet hours, daily notification fatigue thresholds, open/reply/dismissal rates, and explicit mute preferences.
2. **Multimodal Content Understanding**:
   - **Image Posters**: OCR text extraction, detection of discount banners, payment QR codes, bank details, and suspicious phishing links.
   - **Voice Notes**: Speech transcription and tone/urgency detection.
3. **Safety & Risk Guardrails (Hard Override)**:
   - Identifies scam patterns, unverified domain mismatches, new business accounts with high report counts, and suspicious URLs to enforce hard `mute` with `message_type=scam`.
4. **Relational Historical Evidence Retrieval**:
   - Cites relevant historical `message_id`s from `message_history.csv` and `message_events.csv` to justify routing decisions (e.g. prior order confirmations, reported scams, or family chat replies).
5. **Schema & Constraint Compliance**:
   - 100% strict validation of `action`, `message_type`, human-readable `reason`, `confidence` calibration, and semicolon-separated `evidence_message_ids`.

---

## Allowed Output Values

- **`action`**: `notify` | `digest` | `mute`
- **`message_type`**: `personal` | `urgent` | `event` | `payment` | `business_update` | `promotion` | `greeting` | `forward` | `spam` | `scam` | `unknown`
- **`reason`**: Concise, human-readable rationale.
- **`confidence`**: Floating-point number between `0.0` and `1.0`.
- **`evidence_message_ids`**: Semicolon-separated historical message IDs or `none`.

---

## System Architecture

```
Orchestra/
├── dataset/                        # Input CSV files and media assets
│   ├── messages.csv
│   ├── sample_messages.csv
│   ├── users.csv
│   ├── groups.csv
│   ├── group_members.csv
│   ├── business_accounts.csv
│   ├── user_business_history.csv
│   ├── message_history.csv
│   ├── message_events.csv
│   ├── images.csv
│   ├── voice_notes.csv
│   ├── daily_notification_summary.csv
│   ├── output.csv
│   └── media/
├── whatsapp_router/
│   ├── __init__.py
│   ├── data_loader.py             # Data ingestion and indexed graph building
│   ├── multimodal.py              # OCR and Voice Note transcription
│   ├── feature_extractor.py       # Personalized signal & risk score calculation
│   ├── evidence_retriever.py      # Historical evidence lookup
│   ├── routing_engine.py          # Decision logic and confidence calibration
│   └── validator.py              # Output schema & constraint validation
├── generate_dataset.py            # Synthetic benchmark generator
├── main.py                        # Entry point to execute pipeline & package code.zip
├── README.md                      # Architecture documentation
├── output.csv                     # Model predictions for dataset/messages.csv
└── code.zip                       # Submission archive
```

---

## How to Run

### 1. Execute Notification Routing Pipeline
```bash
python main.py
```
This will:
- Ingest `dataset/` (or generate a full synthetic benchmark dataset if `dataset/` is empty).
- Process incoming messages in `dataset/messages.csv`.
- Output `dataset/output.csv` and `output.csv`.
- Generate the solution archive `code.zip`.

### 2. Run Synthetic Benchmark Generator Explicitly
```bash
python generate_dataset.py
```

---

## Submission Artifacts

- **`output.csv`**: Predictions for all incoming messages in `dataset/messages.csv`.
- **`code.zip`**: Complete runnable solution, package files, scripts, and documentation.
