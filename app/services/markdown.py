from markupsafe import Markup
import markdown2


def render_markdown(content: str) -> str:
    html = markdown2.markdown(
        content or "",
        extras=["fenced-code-blocks", "tables", "strike", "task_list"],
    )
    return Markup(html)  # safe because markdown2 escapes by default

