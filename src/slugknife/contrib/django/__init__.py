"""Django integration of slugknife.

Add "slugknife.contrib.django" to INSTALLED_APPS *before* "django.contrib.admin".
Its static file admin/js/urlify.js and its template admin/prepopulated_fields_js.html
then take precedence over Django's, so every admin that prepopulates slugs uses
slugknife with the language from get_slug_language().
"""

import slugknife


def get_slug_language():
    """Language of the transliteration table: SLUGKNIFE_LANGUAGE, else LANGUAGE_CODE.

    Set SLUGKNIFE_LANGUAGE = None to use only the base table (Django's behaviour).
    """
    from django.conf import settings

    return getattr(settings, "SLUGKNIFE_LANGUAGE", settings.LANGUAGE_CODE)


def slugify(value, allow_unicode=False):
    """Drop-in for django.utils.text.slugify, usable as slugify_function of
    django-extensions' AutoSlugField."""
    return slugknife.slugify(value, language=get_slug_language(), allow_unicode=allow_unicode)
