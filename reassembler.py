import sqlite3

from ghcli_manager import clone_repo

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()
chunked_files_paths = []

def repair_file(file_name: str):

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


  with open("output_file", "wb") as output:
      for chunk_path in chunked_files_paths:
          with open(chunk_path, "rb") as chunk:
              output.write(chunk.read())

repair_file("f0f0a955-3fca-4bf5-aa48-8575a9957bc7")