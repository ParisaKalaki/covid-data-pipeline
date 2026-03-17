import os
from pathlib import Path
from google.cloud import storage

# Create client
client = storage.Client()

project_id = (
    os.getenv("PROJECT_ID")
    or os.getenv("GOOGLE_CLOUD_PROJECT")
    or os.getenv("GCLOUD_PROJECT")
    or client.project
)

if not project_id:
    raise RuntimeError(
        "Could not determine project ID. Set PROJECT_ID or GOOGLE_CLOUD_PROJECT."
    )

bucket_name = os.getenv("BUCKET_NAME", f"{project_id}-data-lake-bucket")
bucket = client.bucket(bucket_name)

# Folder containing datasets
data_folder = Path("data")

# Upload all county datasets
for file_path in data_folder.glob("us-counties-*.csv"):
    blob_name = f"raw/{file_path.name}"
    blob = bucket.blob(blob_name)

    print(f"Uploading {file_path} → gs://{bucket_name}/{blob_name}")
    blob.upload_from_filename(file_path)

print("All uploads complete!")