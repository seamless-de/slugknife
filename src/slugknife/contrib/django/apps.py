from django.apps import AppConfig


class SlugknifeConfig(AppConfig):
    name = "slugknife.contrib.django"
    label = "slugknife"
    verbose_name = "slugknife"

    def ready(self):
        from . import checks  # noqa: F401  registers the system checks
