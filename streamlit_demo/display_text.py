"""Localise display text without altering input, evidence or the canonical report."""

import re
from string import Formatter

from streamlit_demo.i18n import CONTENT_EN, language, read_catalog, tr

from streamlit_demo.report_locale import TEXT

VALUES = {
    "unknown": ("No consta", "Unknown"), "yes": ("Sí", "Yes"), "no": ("No", "No"),
    "personal": ("Personal", "Personal"), "professional": ("Profesional", "Professional"),
    "commercial": ("Comercial", "Commercial"), "mixed": ("Mixto", "Mixed"),
    "research_pre_market": ("Investigación previa a la comercialización", "Pre-market research"),
    "development": ("Desarrollo", "Development"), "deployment": ("Despliegue", "Deployment"),
}
VALUE_PATTERN = re.compile(r"(?<=: )(" + "|".join(VALUES) + r")(?=[.;,]|$)")
SENTENCE = re.compile(r"(?<=[.!?]) (?=[A-ZÁÉÍÓÚÜÑ])")


def _make_templates():
    for original, translation in read_catalog("content-templates-en.tsv").items():
        pattern = "".join(re.escape(literal) + (f"(?P<{field}>(?:(?![.!?] [A-ZÁÉÍÓÚÜÑ]).)+?)" if field else "")
                          for literal, field, _, _ in Formatter().parse(original))
        yield re.compile(pattern), translation


TEMPLATES = tuple(_make_templates())
NESTED_TEMPLATES = tuple(pair for pair in TEMPLATES if pair[0].pattern.startswith(
    (r"Evaluar\ transparencia", r"Rol\ declarado", r"Actor\ que")
))


def _argument(value: str) -> str:
    if value in VALUES:
        return VALUES[value][1]
    direct = CONTENT_EN.get(value, tr(value))
    if direct != value:
        return direct
    if ", " in value:
        return ", ".join(_argument(part) for part in value.split(", "))
    number, separator, word = value.partition(" ")
    if separator and number.isdigit():
        return f"{number} {CONTENT_EN.get(word, word)}"
    return value


def _english(value: str) -> str:
    direct = CONTENT_EN.get(value, tr(value))
    if direct != value:
        return direct
    for pattern, translation in NESTED_TEMPLATES:
        if match := pattern.fullmatch(value):
            return translation.format(**{key: _argument(arg) for key, arg in match.groupdict().items()})
    for pattern, translation in TEMPLATES:
        if match := pattern.fullmatch(value):
            return translation.format(**{key: _argument(arg) for key, arg in match.groupdict().items()})
    sentences = SENTENCE.split(value)
    if len(sentences) > 1:
        return " ".join(_english(sentence) for sentence in sentences)
    return VALUE_PATTERN.sub(lambda match: VALUES[match.group(1)][1], value)


def display_text(value: str) -> str:
    locale = language()
    if value in TEXT:
        return TEXT[value][locale]
    if locale == "en":
        return _english(value)
    return VALUE_PATTERN.sub(lambda match: VALUES[match.group(1)][0], value)
