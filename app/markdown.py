from markupsafe import Markup
from markdown_it import MarkdownIt


_markdown = MarkdownIt('commonmark', {'breaks': True, 'html': False})
_markdown.enable(['table', 'strikethrough'])


def render_markdown(text):
    return Markup(_markdown.render(text or ''))
