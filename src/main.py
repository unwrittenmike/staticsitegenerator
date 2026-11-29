from sys import argv

from recursive_copy import copy_static_files, generate_pages_recursive


def main():
    basepath = argv[1] if len(argv) > 1 else "/"
    copy_static_files()
    generate_pages_recursive("./content", "./template.html", "./docs", basepath)


if __name__ == "__main__":
    main()
