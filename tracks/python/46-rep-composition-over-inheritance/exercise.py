"""CMS article export. The newsletter, the website and the partner feed each want a variant.

Every combination of format (plain, html) and add-on (footer, tracking pixel) became a subclass.
The footer code is already written twice. Editorial now wants a "draft" banner that works with
every variant, which with this design means doubling the number of classes.

TODO (see lesson.md): replace the hierarchy with composition: one `Exporter` built from a format
function plus a tuple of extras. Then add the "draft" extra.
"""
from html import escape

FOOTER = "(c) Acme Media. Reply STOP to unsubscribe."


class ArticleRenderer:
    def render(self, article: dict) -> str:
        return f"{article['title']}\n\n{article['body']}"


class HtmlRenderer(ArticleRenderer):
    def render(self, article: dict) -> str:
        return f"<h1>{escape(article['title'])}</h1>\n<p>{escape(article['body'])}</p>"


class HtmlWithFooterRenderer(HtmlRenderer):
    def render(self, article: dict) -> str:
        return super().render(article) + "\n" + FOOTER


class TrackedHtmlWithFooterRenderer(HtmlWithFooterRenderer):
    def render(self, article: dict) -> str:
        return super().render(article) + f'\n<img src="/px.gif?a={article["id"]}">'


class PlainWithFooterRenderer(ArticleRenderer):
    def render(self, article: dict) -> str:
        return super().render(article) + "\n" + FOOTER


RENDERERS = {
    "plain": ArticleRenderer,
    "html": HtmlRenderer,
    "html+footer": HtmlWithFooterRenderer,
    "html+footer+tracking": TrackedHtmlWithFooterRenderer,
    "plain+footer": PlainWithFooterRenderer,
}


def export(article: dict, variant: str) -> str:
    return RENDERERS[variant]().render(article)
