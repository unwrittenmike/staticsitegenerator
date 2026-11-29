from os import listdir, mkdir
from os.path import exists, isfile, join
from pathlib import Path
from shutil import copy, rmtree

from html_utils import generate_page

public_path = "./docs"
static_path = "./static"


def clear_public_directory():
    rmtree(public_path)


def create_public_directory():
    mkdir(public_path)


def copy_static_files():
    if exists(public_path):
        clear_public_directory()
    create_public_directory()
    copy_src_to_public(static_path, public_path)


def copy_src_to_public(src_path, dest_path):
    files = listdir(src_path)
    for file in files:
        file_path = join(src_path, file)
        dest_file_path = join(dest_path, file)
        if isfile(file_path):
            copy(file_path, dest_file_path)
        else:
            mkdir(dest_file_path)
            copy_src_to_public(file_path, dest_file_path)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    files = listdir(dir_path_content)
    for file in files:
        src_file_path = join(dir_path_content, file)
        dest_file_path = join(dest_dir_path, file)
        print(dest_file_path)

        if isfile(src_file_path):
            if not file.endswith(".md"):
                continue
            path = Path(dest_file_path)
            generate_page(
                src_file_path, template_path, path.with_suffix(".html"), basepath
            )
        else:
            mkdir(dest_file_path)
            generate_pages_recursive(
                src_file_path, template_path, dest_file_path, basepath
            )
