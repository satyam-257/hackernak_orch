import os
import sys
import pandas as pd
from whatsapp_router.data_loader import DataLoader
from whatsapp_router.multimodal import MultimodalProcessor
from whatsapp_router.feature_extractor import FeatureExtractor
from whatsapp_router.evidence_retriever import EvidenceRetriever
from whatsapp_router.routing_engine import RoutingEngine
from whatsapp_router.validator import OutputValidator
from package_submission import prepare_submission_package

def run_pipeline(data_dir: str = "dataset", output_file: str = "output.csv"):
    print("=" * 60)
    print("      WhatsApp Notification Router - Execution Pipeline      ")
    print("=" * 60)

    # Step 1: Ensure dataset directory and messages.csv exist
    msg_path = os.path.join(data_dir, "messages.csv")
    if not os.path.exists(msg_path):
        print(f"[Setup] '{msg_path}' not found. Generating synthetic benchmark dataset...")
        from generate_dataset import generate_synthetic_dataset
        generate_synthetic_dataset(data_dir)

    # Step 2: Load and index data
    print(f"\n[1/5] Ingesting CSV datasets from '{data_dir}/'...")
    loader = DataLoader(data_dir=data_dir)
    loader.load_all()
    
    if loader.messages_df is None or loader.messages_df.empty:
        print("[Error] No messages found to route in dataset/messages.csv.")
        return

    print(f" -> Ingested {len(loader.messages_df)} incoming messages to route.")
    print(f" -> Indexed {len(loader.user_map)} users, {len(loader.group_map)} groups, {len(loader.business_map)} business accounts.")

    # Step 3: Initialize processing components
    print("\n[2/5] Initializing Multimodal Processor & Feature Extractor...")
    multimodal_proc = MultimodalProcessor(data_dir=data_dir)
    extractor = FeatureExtractor(loader)
    evidence_retriever = EvidenceRetriever(loader)
    engine = RoutingEngine(loader, evidence_retriever)
    validator = OutputValidator()

    # Step 4: Execute routing engine on every message
    print("\n[3/5] Routing incoming messages...")
    predictions = []
    
    for idx, row in loader.messages_df.iterrows():
        msg_dict = row.to_dict()
        media_type = str(msg_dict.get('media_type', '')).strip().lower()
        media_id = str(msg_dict.get('media_id', '')).strip()
        
        # Multimodal feature extraction with loader metadata fallbacks
        mm_info = {}
        if media_type == 'image' and media_id:
            loader_info = loader.images_map.get(media_id, {})
            mm_info = multimodal_proc.process_image(media_id, loader_info)
        elif media_type == 'voice' and media_id:
            loader_info = loader.voice_notes_map.get(media_id, {})
            mm_info = multimodal_proc.process_voice_note(media_id, loader_info)

        # Signal extraction & Personalized feature calculation
        features = extractor.extract_features(msg_dict, mm_info)

        # Routing decision logic
        pred = engine.route_message(msg_dict, features)
        predictions.append(pred)

    # Step 5: Validate and format predictions against expected dataset
    print("\n[4/5] Validating output schema, sequence, and constraints...")
    validated_preds = validator.validate_all(predictions, loader.messages_df)

    # Format to DataFrame with exact required column order
    output_df = pd.DataFrame(validated_preds)[
        ['message_id', 'action', 'message_type', 'reason', 'confidence', 'evidence_message_ids']
    ]

    # Save output to dataset/output.csv and root output.csv
    dataset_output_path = os.path.join(data_dir, "output.csv")
    output_df.to_csv(dataset_output_path, index=False)
    output_df.to_csv(output_file, index=False)

    print(f" -> Successfully written predictions to '{dataset_output_path}' and '{output_file}'.")
    print("\nSample Routing Results:")
    print(output_df.head(10).to_string())

    # Step 6: Create submission zip containing clean code/ folder
    print("\n[5/5] Packaging solution into 'code.zip'...")
    prepare_submission_package()

    print("\n" + "=" * 60)
    print("Pipeline Execution Completed Successfully!")
    print("=" * 60)

if __name__ == "__main__":
    run_pipeline()
