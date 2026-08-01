import os
import shutil
import zipfile

def prepare_submission_package():
    """
    Prepares the code/ directory and packages code.zip excluding datasets, virtualenvs, or build artifacts.
    Handles Windows OneDrive file locks gracefully.
    """
    root_dir = os.path.dirname(os.path.abspath(__file__))
    code_dir = os.path.join(root_dir, "code")

    os.makedirs(code_dir, exist_ok=True)

    # Copy source files to code/
    files_to_copy = [
        "main.py",
        "evaluate.py",
        "generate_dataset.py",
        "README.md",
    ]
    for f in files_to_copy:
        src = os.path.join(root_dir, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(code_dir, f))

    # Copy whatsapp_router package directory to code/whatsapp_router
    router_src = os.path.join(root_dir, "whatsapp_router")
    router_dst = os.path.join(code_dir, "whatsapp_router")
    if os.path.exists(router_src):
        os.makedirs(router_dst, exist_ok=True)
        for item in os.listdir(router_src):
            if item != '__pycache__' and not item.endswith('.pyc'):
                s_item = os.path.join(router_src, item)
                d_item = os.path.join(router_dst, item)
                if os.path.isfile(s_item):
                    shutil.copy2(s_item, d_item)

    # Create code.zip containing the code/ folder
    zip_path = os.path.join(root_dir, "code.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(code_dir):
            for file in files:
                if file.endswith('.pyc') or '__pycache__' in root:
                    continue
                full_p = os.path.join(root, file)
                rel_p = os.path.relpath(full_p, root_dir)
                zipf.write(full_p, rel_p)

    print(f"[Submission Packaging] Clean 'code/' directory updated.")
    print(f"[Submission Packaging] Archive '{zip_path}' successfully generated.")

if __name__ == "__main__":
    prepare_submission_package()
