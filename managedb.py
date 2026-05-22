import sqlite3
import os
import uuid
import ghcli_manager
import asyncio

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

def create_new_repo(name: str = None):
    if name is None:
        name = str(uuid.uuid4())
    result = ghcli_manager.create_repo(name)
    cur.execute("INSERT INTO repositories (name, url, storage) VALUES (?, ?, ?)", (result["name"], result["url"], 524288000))
    con.commit()
    
    return result

def create_new_file(name: str, fileSize: int, chunkCount: int, originalName: str):
    cur.execute("INSERT INTO files (name, fileSize, chunkCount, originalName) VALUES (?, ?, ?, ?)", (name, fileSize, chunkCount, originalName))
    con.commit()
    return cur.lastrowid

def delete_repo(name: str):
    result = ghcli_manager.delete_repo(name)
    cur.execute("DELETE FROM repositories WHERE name = ?", (name,))
    con.commit()
    
    return result

def create_new_chunk(fileId: int, name: str, repositoryId: int, chunkOrderId: int, chunkSize: int):
    cur.execute("INSERT INTO fileChunks (fileId, name, repositoryId, chunkOrderId, chunkSize) VALUES (?, ?, ?, ?, ?)", (fileId, name, repositoryId, chunkOrderId, chunkSize))
    con.commit()
    return cur.lastrowid

def get_file_id(fileName: str):
    cur.execute("SELECT id FROM files WHERE name = ?", (fileName,))
    result = cur.fetchone()
    return result[0] if result else None

def get_repo_id(repoName: str):
    cur.execute("SELECT id FROM repositories WHERE name = ?", (repoName,))
    result = cur.fetchone()
    return result[0] if result else None


#print(create_new_repo("preview_files"))