"""System checks: warn when Django's own urlify.js or template would win."""

from pathlib import Path

from django.conf import settings
from django.core.checks import Warning, register

APP = "slugknife.contrib.django"
HERE = Path(__file__).resolve().parent


def _app_index(name):
    for index, entry in enumerate(settings.INSTALLED_APPS):
        if entry == name or entry.startswith(name + "."):
            return index
    return None


@register()
def check_slugknife_precedence(app_configs, **kwargs):
    warnings = []
    own, admin = _app_index(APP), _app_index("django.contrib.admin")
    if own is not None and admin is not None and own > admin:
        warnings.append(Warning(
            "slugknife.contrib.django comes after django.contrib.admin in INSTALLED_APPS.",
            hint="Move it before django.contrib.admin, otherwise the admin keeps Django's URLify.",
            id="slugknife.W001",
        ))
    from django.contrib.staticfiles import finders

    found = finders.find("admin/js/urlify.js")
    if found and Path(found).resolve() != HERE / "static" / "admin" / "js" / "urlify.js":
        warnings.append(Warning(
            "admin/js/urlify.js resolves to %s, not to slugknife's file." % found,
            hint="Check INSTALLED_APPS order and STATICFILES_DIRS.",
            id="slugknife.W002",
        ))
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template

    try:
        origin = get_template("admin/prepopulated_fields_js.html").origin.name
    except TemplateDoesNotExist:
        origin = None
    if origin and Path(origin).resolve() != HERE / "templates" / "admin" / "prepopulated_fields_js.html":
        warnings.append(Warning(
            "admin/prepopulated_fields_js.html resolves to %s, not to slugknife's template; "
            "the admin then does not know the slug language." % origin,
            hint="Check INSTALLED_APPS order and template directories.",
            id="slugknife.W003",
        ))
    return warnings
