from django.db import models


class Student(models.Model):
    class Level(models.TextChoices):
        COLLEGE = "college", "Collège"
        LYCEE = "lycee", "Lycée"

    internal_code = models.CharField(
        max_length=32,
        unique=True,
        help_text="Identifiant interne (jamais envoyé au LLM en clair avec le nom).",
    )
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    birth_year = models.PositiveSmallIntegerField()
    level = models.CharField(max_length=10, choices=Level.choices)
    class_name = models.CharField(max_length=40, verbose_name="Classe")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.class_name})"

    @property
    def age_approx(self):
        from datetime import date

        return date.today().year - self.birth_year

    def anonymized_profile(self):
        """Profil pour le LLM — sans nom réel."""
        return {
            "pseudonym": f"ELEVE-{self.internal_code}",
            "age_range": f"{self.age_approx} ans",
            "level": self.get_level_display(),
            "class_group": self.class_name,
        }
