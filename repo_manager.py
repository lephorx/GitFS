import sqlite3
import random

import ghcli_manager
import managedb

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

def get_available_repo(chunk_size: float):
  cur.execute("SELECT id FROM repositories WHERE storage > ? AND name != 'preview_files'", (chunk_size,))
  result = cur.fetchall()
  if result:
    random_int = random.randint(0, len(result) - 1)
    con.commit()
    return result[random_int][0]
  else:
    managedb.create_new_repo()
    return get_available_repo(chunk_size)
  
def add_chunk_to_repo(repo_name: int, chunk_size: float, chunk_uuid: str):
  print(f"Adding chunk ({chunk_uuid}) to repository ({repo_name}) and committing changes")
  cur.execute("UPDATE repositories SET storage = storage - ? WHERE name = ?", (chunk_size, repo_name))
  con.commit()
  print("adding file to repo")
  ghcli_manager.add_files(repo_name)
  print("committing and pushing file to repo")
  ghcli_manager.commit_files(chunk_uuid, repo_name)
  print("file committed and pushed to repo")