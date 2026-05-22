import os
import uuid
import ghcli_manager
import managedb
from pathlib import Path
import sqlite3
import shutil

from repo_manager import add_chunk_to_repo, get_available_repo


CHUNK_SIZE = 50 * 1024 * 1024 

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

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
  file_id = managedb.create_new_file(name, os.path.getsize(file_path), len(chunks_info), file_path.name)

  for chunk in chunks_info:
    repo = get_available_repo(chunk["size"])
    managedb.create_new_chunk(
      file_id,
      chunk["uuid"],
      repo,
      chunk["sequence"], 
      chunk["size"]
    )
    repo_name = con.execute("SELECT name FROM repositories WHERE id = ?", (repo,)).fetchone()[0]
    cur.execute("SELECT url FROM repositories WHERE name = ?", (repo_name,))
    repo_url = cur.fetchone()[0]
    if not os.path.exists(f"./repos/{repo_name}"):
      print(f"Cloning repository ({repo_name}) for chunk upload...")
      ghcli_manager.clone_repo(repo_url, repo_name)
      print(f"Repository ({repo_name}) cloned successfully")
    print(f"Moving chunk ({chunk['uuid']}) to repository..." )
    shutil.move(f"./temp/{chunk['uuid']}", f"./repos/{repo_name}/{chunk['uuid']}")
    print(f"Chunk ({chunk['uuid']}) moved successfully")
    add_chunk_to_repo(repo_name, chunk["size"], chunk["uuid"])
  shutil.rmtree("./temp")
  for repo_dir in Path("./repos").iterdir():
    shutil.rmtree(repo_dir)