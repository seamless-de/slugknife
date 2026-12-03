from pathlib import Path

import pytest
from django.contrib.staticfiles import finders
from django.core.checks import run_checks
from django.core.management import call_command
from django.template.loader import render_to_string
from django.test import override_settings

import slugknife.contrib.django as sk_django

APP_DIR = Path(sk_django.__file__).resolve().parent


@pytest.fixture(scope="module")
def db():
    call_command("migrate", run_syncdb=True, verbosity=0)


def test_admin_urlify_is_replaced_when_app_comes_before_admin():
    assert Path(finders.find("admin/js/urlify.js")).resolve() == APP_DIR / "static" / "admin" / "js" / "urlify.js"


def test_admin_template_passes_language():
    html = render_to_string("admin/prepopulated_fields_js.html", {"prepopulated_fields_json": "[]"})
    assert 'data-language="de"' in html
    assert "admin/js/prepopulate_init.js" in html
    assert 'id="django-admin-prepopulated-fields-constants"' in html


def test_admin_template_passes_empty_language_for_base_table():
    with override_settings(SLUGKNIFE_LANGUAGE=None):
        html = render_to_string("admin/prepopulated_fields_js.html", {"prepopulated_fields_json": "[]"})
    assert 'data-language=""' in html


def test_language_follows_language_code_and_setting():
    assert sk_django.get_slug_language() == "de"
    assert sk_django.slugify("Grüße") == "gruesse"
    with override_settings(LANGUAGE_CODE="en"):
        assert sk_django.slugify("Grüße") == "grusse"
    with override_settings(LANGUAGE_CODE="en", SLUGKNIFE_LANGUAGE="de"):
        assert sk_django.slugify("Grüße") == "gruesse"


def test_no_warnings_with_correct_order():
    assert [w.id for w in run_checks() if w.id.startswith("slugknife.")] == []


def test_warning_when_app_after_admin():
    from django.conf import settings

    apps = [a for a in settings.INSTALLED_APPS if a != "slugknife.contrib.django"] + ["slugknife.contrib.django"]
    with override_settings(INSTALLED_APPS=apps):
        from slugknife.contrib.django.checks import check_slugknife_precedence

        ids = [w.id for w in check_slugknife_precedence(None)]
    assert "slugknife.W001" in ids


def test_autoslugfield_transliterates_new_slug(db):
    from tests.testapp.models import Person

    person = Person.objects.create(first_name="Erika", last_name="Müller")
    assert person.slug == "erika-mueller"


def test_autoslugfield_keeps_existing_slug(db):
    from tests.testapp.models import Person

    person = Person.objects.create(first_name="Max", last_name="Muller", slug="max-muller")
    person.last_name = "Müller"
    person.save()
    person.refresh_from_db()
    assert person.slug == "max-muller"
