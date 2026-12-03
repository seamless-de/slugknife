"""Language-aware slugs with the same result in Python and JavaScript.

The algorithm is kept small so that the generated JavaScript can mirror it step
by step. Both use the tables in ``tables.json``: ``base`` is the transliteration
map of Django's admin (``admin/js/urlify.js``), each language table overrides it.
"""

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

_TABLES_PATH = Path(__file__).with_name("tables.json")

# Whitespace is listed explicitly: Python's \s and JavaScript's \s differ.
# This is the set of str.isspace(); JavaScript uses the same list.
WHITESPACE = "\t\n\x0b\x0c\r\x1c\x1d\x1e\x1f \x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000"
_ASCII_DISALLOWED = re.compile("[^a-z0-9_" + WHITESPACE + "-]")
_SEPARATORS = re.compile("[" + WHITESPACE + "-]+")
_UNICODE_KEEP = set("_-")
_UNICODE_SPACES = re.compile("[" + WHITESPACE + "]")


@lru_cache(maxsize=None)
def _tables():
    with _TABLES_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def languages():
    """Return the language codes that have their own table."""
    return sorted(code for code in _tables() if code != "base")


def _table_for(language):
    """Table for a code like "de", "de-ch" or "de_AT"; empty if there is none."""
    if language is None:
        return {}
    code = str(language).lower().replace("_", "-").split("-")[0]
    if code == "base":
        return {}
    return _tables().get(code, {})


def _map_chars(value, table):
    return "".join(table.get(char, char) for char in value)


def transliterate(value, language=None):
    """Return ``value`` as ASCII: language table, then base table, then accents
    removed by NFKD; characters without an ASCII form are dropped."""
    value = unicodedata.normalize("NFC", str(value))
    value = _map_chars(value, _table_for(language))
    value = _map_chars(value, _tables()["base"])
    value = unicodedata.normalize("NFKD", value)
    return value.encode("ascii", "ignore").decode("ascii")


def _keep_unicode(char):
    return char in _UNICODE_KEEP or unicodedata.category(char)[0] in "LN" or _UNICODE_SPACES.match(char)


def slugify(value, language=None, max_length=None, allow_unicode=False):
    """Return a slug for ``value``.

    ``language`` selects a transliteration table ("de": ä → ae). Without a
    language, only the base table applies (ä → a, like Django's admin).
    ``max_length`` cuts the slug and strips separators left at the end.
    ``allow_unicode`` keeps letters and digits of any script, like Django.
    """
    if allow_unicode:
        value = unicodedata.normalize("NFKC", str(value)).lower()
        value = "".join(char for char in value if _keep_unicode(char))
    else:
        value = transliterate(value, language).lower()
        value = _ASCII_DISALLOWED.sub("", value)
    value = _SEPARATORS.sub("-", value).strip("-_")
    if max_length:
        value = value[:max_length].rstrip("-_")
    return value
