import ghcli_manager
import managedb
import os

from splitter import splitFile

def upload_file(file_path: str):
  splitFile(file_path)

upload_file("sample_files/waterBottle.blend")