"""Fetch a pinned MLX snapshot using the metadata of a recorded run."""
import json,sys
from huggingface_hub import snapshot_download
m=json.load(open('runs/'+sys.argv[1]+'.json'))['meta']
snapshot_download(m['model'],revision=m['revision'],local_dir=sys.argv[2],
                  allow_patterns=['*.json','*.txt','*.safetensors','*.jinja'])
