import sqlite3

import ghcli_manager
import managedb
import os
from reassembler import reassemble

from splitter import splitFile

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()
  

def upload_file(file_path: str):
  print("uploading file " + file_path)
  splitFile(file_path)

for files in os.listdir("./sample_files"):
  upload_file(f"./sample_files/{files}")

files = cur.execute("SELECT name FROM files").fetchall()

for (file,) in files:
  print("downloading files " + file)
  reassemble(file)