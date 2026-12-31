import os
from pathlib import Path

from dotenv import load_dotenv
from roboflow import Roboflow

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

rf = Roboflow(api_key=os.environ["ROBOFLOW_API_KEY"])
project = rf.workspace("joes-workspace-2i2ut").project("vera-ml")

for image in sorted((ROOT / "Vision" / "train_data").glob("*.jpg")):
    project.single_upload(
        image_path=str(image),
        split="train",                                  # "train", "valid", or "test"
        batch_name="api-batch-1",                       # Optional
    )
    print("uploaded", image.name)
