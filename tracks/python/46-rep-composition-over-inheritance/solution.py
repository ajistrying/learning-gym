"""CMS article export: an Exporter is a format plus any extras, composed instead of inherited."""
from collections.abc import Callable
from dataclasses import dataclass
from html import escape

FOOTER = "(c) Acme Media. Reply STOP to unsubscribe."

Format = Callable[[dict], str]
Extra = Callable[[str, dict], str]


def plain(article: dict) -> str:
    return f"{article['title']}\n\n{article['body']}"


def html(article: dict) -> str:
    return f"<h1>{escape(article['title'])}</h1>\n<p>{escape(article['body'])}</p>"


def footer(text: str, article: dict) -> str:
    return text + "\n" + FOOTER


def tracking(text: str, article: dict) -> str:
    return text + f'\n<img src="/px.gif?a={article["id"]}">'


def draft(text: str, article: dict) -> str:
    return "[DRAFT] " + text


@dataclass(frozen=True)
class Exporter:
    format: Format
    extras: tuple[Extra, ...] = ()

    def render(self, article: dict) -> str:
        text = self.format(article)
        for extra in self.extras:
            text = extra(text, article)
        return text


FORMATS: dict[str, Format] = {"plain": plain, "html": html}
EXTRAS: dict[str, Extra] = {"footer": footer, "tracking": tracking, "draft": draft}


def export(article: dict, variant: str) -> str:
    fmt, *extras = variant.split("+")
    return Exporter(FORMATS[fmt], tuple(EXTRAS[name] for name in extras)).render(article)
