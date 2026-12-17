from django.db import models


class NamedReference(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True)

    class Meta:
        abstract = True
        ordering = ("name",)

    def __str__(self):
        return self.name


class Country(NamedReference):
    code = models.CharField(max_length=2, unique=True, help_text="ISO 3166-1 alpha-2 code")


class Specialty(NamedReference):
    pass


class Skill(NamedReference):
    pass


class DegreeLevel(NamedReference):
    rank = models.PositiveSmallIntegerField(default=0)

    class Meta(NamedReference.Meta):
        ordering = ("rank", "name")


class Language(NamedReference):
    code = models.CharField(max_length=10, blank=True)


class Industry(NamedReference):
    pass
