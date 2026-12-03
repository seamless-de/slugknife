from django.db import models
from django_extensions.db.fields import AutoSlugField

from slugknife.contrib.django import slugify


class Person(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    slug = AutoSlugField(populate_from=("first_name", "last_name"), slugify_function=slugify, unique=True)

    class Meta:
        app_label = "testapp"
