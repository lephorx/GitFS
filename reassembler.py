from pathlib import Path
import sqlite3
import shutil


from ghcli_manager import clone_repo

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

def repair_file(file_name: str):
  chunked_files_paths = []
  
  chunks = cur.execute(
      """SELECT name, repositoryId, chunkOrderId 
          FROM fileChunks 
          WHERE fileId = (SELECT id FROM files WHERE name = ?) 
          ORDER BY chunkOrderId ASC""", 
      (file_name,)
    ).fetchall()
  
  for chunk in chunks:
    repo = cur.execute("SELECT name, url FROM repositories WHERE id = ?", (chunk[1],)).fetchone()
    clone_repo(repo[1], repo[0])
    chunked_files_paths.append(f"./repos/{repo[0]}/{chunk[0]}")

  name = cur.execute("SELECT originalName FROM files WHERE name = ?", (file_name,)).fetchone()[0]
  
  with open(f"./repaired/{name}", 'wb') as repaired_file:
    for chunk_path in chunked_files_paths:
      with open(chunk_path, 'rb') as chunk_file:
        repaired_file.write(chunk_file.read())

  for repo_dir in Path("./repos").iterdir():
    shutil.rmtree(repo_dir)
  




repair_file("97248d8e-e799-413f-9993-ddecc4286e97")