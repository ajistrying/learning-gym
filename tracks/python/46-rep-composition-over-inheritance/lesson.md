# Refactoring rep: deep inheritance → composition

**The smell.** A class per *combination*: `HtmlWithFooterRenderer`, `TrackedHtmlWithFooterRenderer`,
`PlainWithFooterRenderer`... Two independent axes (format and add-ons) were forced into one
hierarchy, so the add-on code is duplicated per format and each new add-on multiplies the class
count. A "draft" banner would need a draft version of every existing class.

**Why it hurts.** Inheritance is one axis of variation, fixed at class-definition time. To
understand `TrackedHtmlWithFooterRenderer.render` you read four classes up the chain and follow
`super()`. You can't get "html + tracking, no footer" without writing yet another class.

**The move: replace inheritance with delegation (composition)**
1. Name the axes. Here: *format* (how an article becomes text) and *extras* (things applied to
   that text afterwards).
2. Turn each leaf of each axis into a small standalone piece. In Python a plain function is the
   lightest piece: `html(article) -> str`, `footer(text, article) -> str`.
3. Create one class that *has* a format and a sequence of extras, and runs them in order. That is
   composition: behaviour comes from the parts you hand it, not from parents.
4. Replace the table of classes with tables of parts (`FORMATS`, `EXTRAS`) and build the exporter
   from the variant name (`"html+footer+tracking"`). Every combination now works, including ones
   nobody wrote.
5. Delete the subclasses. The new extra is one function and one dict entry.

(This is the decorator pattern's idea, done with functions instead of wrapper classes.)

## Your task (`exercise.py`)
`export(article, variant)` returns exactly what it returns today for the five existing variants
(an unknown format still raises `KeyError`), and:

1. No class in the module inherits from another class defined in the module.
2. `Exporter(format, extras=())` with `render(article) -> str`: `format` is a callable
   `article -> str`; `extras` is a tuple of callables `(text, article) -> str`, applied in order.
3. `FORMATS` maps `"plain"` and `"html"` to format callables; `EXTRAS` maps `"footer"` and
   `"tracking"` to extras. `export` splits the variant on `"+"`: first part is the format, the rest
   are extras, so `"html+tracking"` and `"plain+footer+tracking"` now work too.
4. **New extra:** `"draft"` in `EXTRAS` prefixes the text with `"[DRAFT] "`, with any format.

## How this connects
- **09-composition**: the principle; this is the refactoring that gets you there from legacy code.
- **13-strategy**: `FORMATS` entries are strategies; extras are a pipeline of them.
- **45-rep-speculative-generality**: composition is worth it here because there are many real
  variants; with one variant it would be speculative.
