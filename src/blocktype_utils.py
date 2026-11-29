from enum import Enum


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def is_heading(text):
    return text.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### "))


def is_code(text):
    return len(text) >= 6 and text.startswith("```") and text.endswith("```")


def is_quote(text):
    lines = text.split("\n")
    all_valid = all(line.startswith(">") for line in lines)
    return all_valid


def is_unordered_list(text):
    lines = text.split("\n")
    all_valid = all(line.startswith("- ") for line in lines)
    return all_valid


def is_ordered_list(text):
    is_list = False
    lines = text.split("\n")
    for i, line in enumerate(lines, start=1):
        start = str(i) + ". "
        if line.startswith(start):
            is_list = True
        else:
            is_list = False
            break
    return is_list
