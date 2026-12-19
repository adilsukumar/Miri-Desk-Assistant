"""Fetch the local speech assets for Miri Plus. No keys or private state needed."""
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent

def verified(path,expected):
    if not path.is_file():return False
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()==expected

def install():
    for name,entry in json.loads((ROOT/'assets.json').read_text('utf8')).items():
        target=(ROOT/name).resolve()
        if not target.is_relative_to(ROOT) or not entry['url'].startswith('https://huggingface.co/'):
            raise ValueError(name)
        if verified(target,entry['sha256']):
            print('Verified',name)
            continue
        target.parent.mkdir(parents=True,exist_ok=True)
        print('Downloading',name,flush=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as folder:
            temp=Path(folder)/'asset'
            with urlopen(entry['url'],timeout=180) as response,temp.open('wb') as stream:
                shutil.copyfileobj(response,stream)
            if not verified(temp,entry['sha256']):
                raise ValueError('Unexpected asset checksum for '+name)
            temp.replace(target)

if __name__=='__main__':install()
