import sqlite3
import random

import managedb

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

def get_available_repo(chunk_size: float):
  cur.execute("SELECT id FROM repositories WHERE storage < ?", (52428800,))
  result = cur.fetchall()
  if result:
    random_int = random.randint(0, len(result) - 1)
    cur.execute("UPDATE repositories SET storage = storage - ? WHERE id = ?", (chunk_size, result[random_int][0]))
    return result[random_int][0]
  else:
    managedb.create_new_repo()
    return get_available_repo(chunk_size)