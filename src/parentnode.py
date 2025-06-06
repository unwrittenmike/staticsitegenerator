from htmlnode import HtmlNode

class ParentNode(HtmlNode):
    def __init__(self, tag, children, props=None):
        super().__init__(tag, None, children, props)
    
    def to_html(self):
        if not self.children:
            raise ValueError("ParentNode must have children to convert to HTML.")
        
        if not self.tag:
            raise ValueError("ParentNode must have a tag to convert to HTML.")
        
        children_html = "".join(child.to_html() for child in self.children)
        
        props_html = self.props_to_html()
        
        if props_html:
            return f"<{self.tag} {props_html}>{children_html}</{self.tag}>"
        
        return f"<{self.tag}>{children_html}</{self.tag}>"
        
      