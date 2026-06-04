from datetime import date

from django import forms

from students.models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'internal_code', 'first_name', 'last_name', 'birth_year', 'level', 'class_name',
            # Contact famille
            'parent_full_name', 'parent_phone', 'parent_email', 'parent_preferred_language',
        ]
        widgets = {
            'internal_code': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ex: TN-2024-001'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom de famille'}),
            'birth_year': forms.NumberInput(attrs={'class': 'form-input', 'min': 2006, 'max': 2016}),
            'level': forms.Select(attrs={'class': 'form-input'}),
            'class_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ex: 7ème A'}),
            'parent_full_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Mère, père ou tuteur'}),
            'parent_phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+216 ...'}),
            'parent_email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'parent@exemple.tn'}),
            'parent_preferred_language': forms.Select(attrs={'class': 'form-input'}),
        }
        labels = {
            'internal_code': 'Code interne',
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'birth_year': 'Année de naissance',
            'level': 'Niveau',
            'class_name': 'Classe',
            'parent_full_name': 'Nom du parent / tuteur',
            'parent_phone': 'Téléphone parent',
            'parent_email': 'Email parent',
            'parent_preferred_language': 'Langue préférée',
        }

    def clean_internal_code(self):
        code = self.cleaned_data.get('internal_code', '').strip()
        if not code:
            raise forms.ValidationError("Le code interne est requis.")
        queryset = Student.objects.filter(internal_code=code)
        if self.instance and self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise forms.ValidationError(
                f"Le code interne '{code}' est déjà utilisé par un autre élève."
            )
        return code

    def clean_birth_year(self):
        birth_year = self.cleaned_data.get('birth_year')
        if birth_year is None:
            raise forms.ValidationError("L'année de naissance est requise.")
        current_year = date.today().year
        age = current_year - birth_year
        if age < 10 or age > 18:
            raise forms.ValidationError(
                f"L'année de naissance {birth_year} correspond à un âge de {age} ans. "
                "L'âge doit être entre 10 et 18 ans."
            )
        return birth_year

    def clean_parent_email(self):
        email = self.cleaned_data.get('parent_email', '').strip().lower()
        return email
