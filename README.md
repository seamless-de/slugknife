# slugknife

Language-aware slugs with the same result in Python, JavaScript and the Django admin.

Django's admin turns „Grünflächenamt“ into `grunflachenamt`, and Django declined to change that
([ticket #26077](https://code.djangoproject.com/ticket/26077)). German readers expect `gruenflaechenamt`.
slugknife transliterates with a table per language (`ä → ae`, `ö → oe`, `ü → ue`, `ß → ss` for German) on top of
Django's own admin transliteration map, and computes the slug with one small algorithm that exists twice, in Python and
in JavaScript. The JavaScript files are generated from the same `tables.json`, and both implementations run the same
test vectors.

- No dependencies. Python 3.9 or newer.
- Optional Django integration (tested with Django 4.2 and 5.2): replaces the admin's `URLify` and passes the slug
  language to it, so admins that prepopulate slugs through Django's `prepopulated_fields` use slugknife without code
  changes.
- A `slugify` function for `django-extensions`' `AutoSlugField`.

## Install

```
pip install "slugknife @ git+https://github.com/seamless-de/slugknife.git@v1.0.0"
```

## Python

```python
from slugknife import slugify

slugify("Öffnungszeiten – Bürgerbüro & Grünflächenamt!", language="de")  # 'oeffnungszeiten-buergerbuero-gruenflaechenamt'
slugify("Grünflächenamt")                              # 'grunflachenamt'  (no language: like Django)
slugify("Москва и Санкт-Петербург")                   # 'moskva-i-sankt-peterburg'
slugify("Straße & Ölmühle", language="de", max_length=8)  # 'strasse'
slugify("Grüße aus Zürich", allow_unicode=True)        # 'grüße-aus-zürich'
```

`language` takes a code like `de`, `de-ch` or `de_AT`; the part before the separator selects the table. Without a
language, or with a language that has no table, only the base table applies. The base table is Django's admin map
(Latin, Greek, Turkish, Romanian, Russian, Ukrainian, Czech, Slovak, Polish, Latvian, Arabic, Lithuanian, Serbian,
Azerbaijani, Georgian) plus `Œ`, `œ` and `ẞ`. After the tables, accents that are left are removed by Unicode
decomposition; characters without an ASCII form are dropped.

## JavaScript

`src/slugknife/js/slugknife.js` works as a CommonJS module and as a plain browser script (`window.slugknife`).

```js
const { slugify } = require('./slugknife.js');
slugify('Grünflächenamt', { language: 'de' });                // 'gruenflaechenamt'
slugify('Grüße', { language: 'de', maxLength: 50 });
```

## Django

```python
INSTALLED_APPS = [
    "slugknife.contrib.django",   # before django.contrib.admin
    "django.contrib.admin",
    # ...
]
```

Run `collectstatic` afterwards. The app ships `admin/js/urlify.js` and the template
`admin/prepopulated_fields_js.html`; both take precedence over Django's because the app comes first. Django's
`prepopulate.js` keeps calling `URLify(text, maxLength, allowUnicode)`, and slugknife provides exactly that function.
The template passes the slug language to the page through `slugknife/settings.js`.

The slug language is `SLUGKNIFE_LANGUAGE` if set, otherwise `LANGUAGE_CODE`. `SLUGKNIFE_LANGUAGE = None` uses the base
table only. System checks `slugknife.W001` to `W003` warn when the app order or another static file or template keeps
Django's behaviour.

With `django-extensions`:

```python
from django_extensions.db.fields import AutoSlugField
from slugknife.contrib.django import slugify

slug = AutoSlugField(populate_from=("first_name", "last_name"), slugify_function=slugify)
```

## Existing slugs

slugknife only computes slugs; it does not decide when they are computed. Django's admin prepopulates a slug field only
while it is empty, and `AutoSlugField` fills only empty fields with its default `overwrite=False`. With
`overwrite=True`, or any code that recomputes slugs, a new slugknife version can change slugs that already exist.

## Stability

Results for the same input and language only change in a new major version. New language tables and new
integrations come in minor versions; a new table only affects callers who select that language.

Python and JavaScript give the same result for characters both runtimes know. Unicode decomposition and the letter and
digit classes follow the Unicode version of the runtime (Python 3.9 and 3.10: Unicode 13; current browsers and Node:
newer). Characters added in newer Unicode versions can therefore differ, mainly with `allow_unicode=True`.

## Planned

Integrations for `django-autoslug`, tests with FeinCMS and feincms3, later django CMS and django SHOP. A way to choose
the language per field for multilingual sites. More language tables when a project needs them; contributions welcome.

## Development

```
python -m venv .venv && .venv/bin/pip install -e ".[test]"
python tools/build_js.py        # regenerate the JavaScript files after changing tables.json or the template
.venv/bin/python -m pytest      # Python and JavaScript (needs node) against tests/vectors.json and Django's urlify.js
```

## License

MIT, see `LICENSE`. The base table and `tests/fixtures/django_urlify_5_2.js` come from Django (BSD-3-Clause), see
`NOTICE`.
