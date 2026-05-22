import sqlite3
import subprocess
import json
import os

DB_PATH = "./db/gitfs.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

def gh(args: list[str]) -> str:
    result = subprocess.run(
        ["gh"] + args,
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"gh error: {result.stderr.strip()}")
    return result.stdout

def run_command(args: list[str]) -> str:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Command error: {result.stderr.strip()}")
    return result.stdout

def create_repo(repo_name: str) -> dict:
    gh(["repo", "create", repo_name, "--private"])
    output = gh(["repo", "view", repo_name, "--json", "name,url"])
    return json.loads(output)

def delete_repo(repo_name: str):
    gh(["repo", "delete", repo_name, "--yes"])

def check_repo_existence(repo_name: str) -> bool:
    try:
        gh(["repo", "view", repo_name])
        return True
    except RuntimeError:
        return False
    
def clone_repo(repo_url: str, repo_name: str):
    repo_path = f"./repos/{repo_name}"
    if not os.path.exists(repo_path):
        gh(["repo", "clone", repo_url, repo_path])
    return repo_path

def remove_local_repo(repo_name: str):
    repo_path = f"./repos/{repo_name}"
    run_command(["rm", "-rf", repo_path])

def delete_every_storage_repo():
    output = gh(["repo", "list", "--json", "name"])
    repos = json.loads(output)
    for repo in repos:
        delete_repo(repo["name"])

def add_files(repo_name: str):
    repo_path = f"./repos/{repo_name}"
    run_command(["git", "-C", repo_path, "add", "."])

def commit_files(name: str, repo_name: str):
    repo_path = f"./repos/{repo_name}"
    run_command(["git", "-C", repo_path, "commit", "-m", f"Add file: {name}"])
    run_command(["git", "-C", repo_path, "push"])