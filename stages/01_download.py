import requests
import os

def download_file(url, path):
    response = requests.get(url, stream=True)
    with open(path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

os.makedirs('download', exist_ok=True)

files = [
    {
        "url": "https://zenodo.org/api/records/1411506/files/pria_prospective.csv.gz/content",
        "filename": "pria_prospective.csv.gz"
    },
    {
        "url": "https://zenodo.org/api/records/1411506/files/pria_rmi_cv.tar.gz/content",
        "filename": "pria_rmi_cv.tar.gz"
    },
    {
        "url": "https://zenodo.org/api/records/1411506/files/pria_rmi_pcba_cv.tar.gz/content",
        "filename": "pria_rmi_pcba_cv.tar.gz"
    }
]

for file in files:
    print(f"Downloading {file['filename']}...")
    download_file(file['url'], os.path.join('download', file['filename']))
