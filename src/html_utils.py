from os.path import dirname

from leafnode import LeafNode
from markdown_utils import (
    BlockType,
    block_to_block_type,
    extract_title,
    markdown_to_blocks,
    text_to_textnodes,
)
from parentnode import ParentNode
from textnode import text_node_to_html_node


def markdown_to_html_node(markdown):
    html_nodes = []
    blocks = markdown_to_blocks(markdown)
    for block in blocks:
        html_nodes.append(block_to_html_node(block))
    return ParentNode("div", html_nodes)


def block_to_html_node(block):
    block_type = block_to_block_type(block)
    if block_type == BlockType.PARAGRAPH:
        children = text_to_children(" ".join(block.split()))

        return ParentNode("p", children)

    elif block_type == BlockType.CODE:
        code = "".join(block.splitlines(keepends=True)[1:-1])
        return ParentNode("pre", [LeafNode("code", code)])

    elif block_type == BlockType.ORDERED_LIST:
        children = []
        list_items = block.splitlines()
        for item in list_items:
            inline_nodes = text_to_children(item.split(". ", 1)[1])
            children.append(ParentNode("li", inline_nodes))
        return ParentNode("ol", children)

    elif block_type == BlockType.UNORDERED_LIST:
        children = []
        list_items = block.splitlines()
        for item in list_items:
            inline_nodes = text_to_children(item[2:])
            children.append(ParentNode("li", inline_nodes))
        return ParentNode("ul", children)

    elif block_type == BlockType.HEADING:
        level = len(block) - len(block.lstrip("#"))
        text = block[level + 1 :].strip()
        return ParentNode(f"h{level}", text_to_children(text))

    elif block_type == BlockType.QUOTE:
        lines = [line.lstrip(">").strip() for line in block.splitlines()]
        text = " ".join(" ".join(lines).split())
        return ParentNode("blockquote", text_to_children(text))

    raise ValueError(f"unhandled block type: {block_type}")


def text_to_children(text):
    text_nodes = text_to_textnodes(text)
    html_nodes = []
    for node in text_nodes:
        html_nodes.append(text_node_to_html_node(node))
    return html_nodes


def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(template_path) as template_file:
        template_string = template_file.read()
    with open(from_path) as content_file:
        content_string = content_file.read()

    content = markdown_to_html_node(content_string).to_html()
    title = extract_title(content_string)

    template_with_title_and_content = (
        template_string.replace("{{ Title }}", title)
        .replace("{{ Content }}", content)
        .replace('href="/', 'href="' + basepath)
        .replace('src="/', 'src="' + basepath)
    )

    with open(dest_path, "w") as f:
        f.write(template_with_title_and_content)

    print(dirname(dest_path))
    print(dest_path)
