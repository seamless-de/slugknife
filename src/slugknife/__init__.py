"""slugknife: language-aware slugs for Python, JavaScript and Django."""

from .core import languages, slugify, transliterate

__version__ = "1.0.0"
__all__ = ["languages", "slugify", "transliterate", "__version__"]
