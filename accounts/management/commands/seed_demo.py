from datetime import date, timedelta

from django.core.management.base import BaseCommand

from accounts.models import Role, User
from education.models import RiskThreshold, WeeklyEntry
from education.services import process_weekly_entry
from students.models import Student


class Command(BaseCommand):
    help = (
        "Crée utilisateurs démo, élèves (avec contacts famille), "
        "et une saisie à risque pour déclencher l'alerte et les notifications."
    )

    def handle(self, *args, **options):
        RiskThreshold.get_active()

        users = [
            ("enseignant", Role.OPERATOR, "Enseignant"),
            ("conseiller", Role.SUPERVISOR, "Conseiller"),
            ("direction", Role.ADMIN, "Direction"),
        ]
        for username, role, first in users:
            u, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "role": role,
                    "first_name": first,
                    "email": f"{username}@ecole.tn",
                    "is_active": True,
                },
            )
            u.role = role
            u.is_active = True
            u.set_password("demo1234")
            u.save()
            if created:
                self.stdout.write(f"Utilisateur créé : {username} / demo1234")
            else:
                self.stdout.write(f"Mot de passe réinitialisé : {username}")

        # Élèves démo AVEC contacts famille (un parent partagé pour Youssef + Salma,
        # ce qui permet de tester le cas "un parent, plusieurs enfants").
        students_data = [
            ("TN-2024-001", "Youssef", "Ben Ali", 2011, "3A", Student.Level.COLLEGE,
             "Khaled Ben Ali", "+216 20 111 222", "parent.demo@famille.tn", "fr"),
            ("TN-2024-002", "Salma", "Trabelsi", 2010, "2B", Student.Level.COLLEGE,
             "Leila Trabelsi", "+216 20 333 444", "parent.demo@famille.tn", "ar"),
            ("TN-2024-003", "Omar", "Mansour", 2008, "1S", Student.Level.LYCEE,
             "", "", "", "fr"),
        ]
        for code, fn, ln, by, cls, lvl, pname, pphone, pemail, plang in students_data:
            Student.objects.update_or_create(
                internal_code=code,
                defaults={
                    "first_name": fn,
                    "last_name": ln,
                    "birth_year": by,
                    "class_name": cls,
                    "level": lvl,
                    "parent_full_name": pname,
                    "parent_phone": pphone,
                    "parent_email": pemail,
                    "parent_preferred_language": plang,
                },
            )

        teacher = User.objects.get(username="enseignant")
        s1 = Student.objects.get(internal_code="TN-2024-001")
        week = date.today() - timedelta(days=date.today().weekday())

        entry, _ = WeeklyEntry.objects.update_or_create(
            student=s1,
            week_start=week,
            defaults={
                "absences": 4,
                "control_grade": "8.50",
                "previous_grade": "14.00",
                "behavioral_incident": True,
                "observation": "Isolement, baisse brutale des résultats.",
                "recorded_by": teacher,
            },
        )
        _, alert = process_weekly_entry(entry)
        if alert:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Alerte démo créée (score {alert.risk_score}, "
                    f"pont psych : {alert.suggests_psych_dossier})"
                )
            )

        self.stdout.write(self.style.SUCCESS(
            "Données démo prêtes. Email parent de démo : parent.demo@famille.tn"
        ))
