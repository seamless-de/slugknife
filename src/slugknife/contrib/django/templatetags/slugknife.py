from django import template

from .. import get_slug_language

register = template.Library()


@register.simple_tag
def slugknife_language():
    """The slug language for the admin; empty for the base table only."""
    language = get_slug_language()
    return "" if language is None else language
