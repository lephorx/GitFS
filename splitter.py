import os
import uuid
import managedb
from pathlib import Path

from repo_manager import get_available_repo


CHUNK_SIZE = 50 * 1024 * 1024 

def splitFile(file_path):
  file_path = Path(file_path)

  if not file_path.exists():
    raise FileNotFoundError(f"File not found: {file_path}")
  

  Path("./temp").mkdir(exist_ok=True)
  
  
  chunks_info = []
  with open(file_path, 'rb') as f:
    chunk_num = 0
    while True:
      chunk_data = f.read(CHUNK_SIZE)
      if not chunk_data:
        break
      
      chunk_id = str(uuid.uuid4())
      chunk_path = f"./temp/{chunk_id}"
      
      with open(chunk_path, 'wb') as chunk_file:
        chunk_file.write(chunk_data)
      
      chunks_info.append({
        "sequence": chunk_num,
        "uuid": chunk_id,
        "size": len(chunk_data)
      })
      
      chunk_num += 1

  name = str(uuid.uuid4())
  file_id = managedb.create_new_file(name, os.path.getsize(file_path), len(chunks_info))

  for chunk in chunks_info:
    managedb.create_new_chunk(
      file_id,
      chunk["uuid"],
      get_available_repo(chunk["size"]),
      chunk["sequence"], 
      chunk["size"]
    )

