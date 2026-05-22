import sqlite3
import os
import shutil

if os.path.exists("./db"):
    shutil.rmtree("./db")

print("Existing database deleted")

os.makedirs("./db", exist_ok=True)

import managedb
 

import ghcli_manager


DB_PATH = "./db/gitfs.db"

con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

cur.executescript("""
    CREATE TABLE IF NOT EXISTS repositories (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        name    TEXT    NOT NULL UNIQUE,
        url     TEXT    NOT NULL,
        storage FLOAT    NOT NULL
    );

    CREATE TABLE IF NOT EXISTS files (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        name         TEXT    NOT NULL,
        fileSize     INTEGER NOT NULL,
        chunkCount   INTEGER NOT NULL DEFAULT 0,
        createdAt    INTEGER NOT NULL DEFAULT (unixepoch()),
        originalName TEXT    NOT NULL
    );

    CREATE TABLE IF NOT EXISTS fileChunks (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        fileId       INTEGER NOT NULL,
        name         TEXT    NOT NULL,
        repositoryId INTEGER NOT NULL,
        chunkOrderId INTEGER NOT NULL,
        chunkSize    INTEGER NOT NULL,
        FOREIGN KEY (fileId)       REFERENCES files(id),
        FOREIGN KEY (repositoryId) REFERENCES repositories(id)
    );
""")
print(f"Database initialised at {DB_PATH}")

ghcli_manager.delete_every_storage_repo()
print("Deleted all existing storage repositories")

managedb.create_new_repo("preview_files")
print("Preview repository 'preview_files' created")

if os.path.exists("./repos"):
    shutil.rmtree("./repos")
if os.path.exists("./temp"):
    shutil.rmtree("./temp")


print("Cleaned up temp and repos directories")

con.commit()
con.close()