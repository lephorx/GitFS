import pytest
import sqlite3
import sys
from pathlib import Path
import uuid
sys.path.insert(0, str(Path(__file__).parent.parent))

import managedb
import ghcli_manager

DB_PATH = "./db/gitfs.db"


def test_create_delete_repo():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()  

    ## create repo for testing
    uuid_value = uuid.uuid4()
    name = str(uuid_value)
    repo = managedb.create_new_repo(name)
    assert repo is not None  
    assert repo["name"] == str(name)
    repo_in_db = cur.execute("SELECT * FROM repositories WHERE name = ?", (name,)).fetchone()
    assert repo_in_db is not None 
    assert ghcli_manager.check_repo_existence(name) == True

    ## delete same repo for testing and cleanup
    managedb.delete_repo(str(name))
    repo_in_db_after_delete = cur.execute("SELECT * FROM repositories WHERE name = ?", (name,)).fetchone()
    assert repo_in_db_after_delete is None
    assert ghcli_manager.check_repo_existence(name) == False

    con.commit()

