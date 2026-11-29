import re

from blocktype_utils import (
    BlockType,
    is_code,
    is_heading,
    is_ordered_list,
    is_quote,
    is_unordered_list,
)
from textnode import TextNode, TextType


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
        else:
            parts = node.text.split(delimiter)

            if len(parts) % 2 == 0:
                raise ValueError("unmatched delimeter in: " + node.text)
            else:
                for i, part in enumerate(parts):
                    if part == "":
                        continue
                    if i % 2 == 0:
                        new_nodes.append(TextNode(part, TextType.TEXT))
                    else:
                        new_nodes.append(TextNode(part, text_type))

    return new_nodes


def extract_markdown_images(text: str):
    match = re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return match


def extract_markdown_links(text: str):
    match = re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return match


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        split_pattern = r"(!\[(?:[^\[\]]*)\]\((?:[^\(\)]*)\))"
        sections = re.split(split_pattern, node.text)
        node_type = node.text_type
        for i, section in enumerate(sections):
            if section == "":
                continue
            if i % 2 == 0:
                new_nodes.append(TextNode(section, node_type))
            else:
                image_parts = extract_markdown_images(section)
                alt, url = image_parts[0]
                new_nodes.append(TextNode(alt, TextType.IMAGE, url))
    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        split_pattern = r"(?<!!)(\[(?:[^\[\]]*)\]\((?:[^\(\)]*)\))"

        sections = re.split(split_pattern, node.text)
        node_type = node.text_type
        for i, section in enumerate(sections):
            if section == "":
                continue
            if i % 2 == 0:
                new_nodes.append(TextNode(section, node_type))
            else:
                image_parts = extract_markdown_links(section)
                alt, url = image_parts[0]
                new_nodes.append(TextNode(alt, TextType.LINK, url))
    return new_nodes


def text_to_textnodes(text) -> list[TextNode]:

    text_node = TextNode(text, TextType.TEXT)
    split_by_bold_nodes = split_nodes_delimiter([text_node], "**", TextType.BOLD)
    split_by_italics_nodes = split_nodes_delimiter(
        split_by_bold_nodes, "_", TextType.ITALIC
    )
    split_by_code_nodes = split_nodes_delimiter(
        split_by_italics_nodes, "`", TextType.CODE
    )
    split_by_image_nodes = split_nodes_image(split_by_code_nodes)
    split_by_link_nodes = split_nodes_link(split_by_image_nodes)

    return split_by_link_nodes


def markdown_to_blocks(text):
    sanitized = []
    split_text = re.split(r"\n\s*\n", text)
    for item in split_text:
        sanitized_item = item.strip()
        if sanitized_item == "":
            continue
        sanitized.append(sanitized_item)
    return sanitized


def block_to_block_type(text) -> BlockType:

    if is_heading(text):
        return BlockType.HEADING
    elif is_quote(text):
        return BlockType.QUOTE
    elif is_unordered_list(text):
        return BlockType.UNORDERED_LIST
    elif is_ordered_list(text):
        return BlockType.ORDERED_LIST
    elif is_code(text):
        return BlockType.CODE
    else:
        return BlockType.PARAGRAPH


def extract_title(markdown):
    for line in markdown.split("\n"):
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    raise ValueError("markdown has no h1 header")
