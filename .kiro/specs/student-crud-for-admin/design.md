# Design Document: student-crud-for-admin

## Overview

Ce document décrit la conception d'un système CRUD complet pour la gestion des élèves, accessible uniquement aux utilisateurs ayant le rôle "admin" (direction). Le système permet de créer, lister, consulter, modifier et supprimer des élèves dans l'application Django de gestion éducative tunisienne. Toutes les opérations de modification (création, édition, suppression) sont restreintes au rôle ADMIN via des décorateurs de permission, tandis que la consultation reste accessible à tous les utilisateurs authentifiés conformément au comportement existant de l'application.

## Architecture

```mermaid
graph TD
    A[User Request] --> B{Authentication Check}
    B -->|Not Authenticated| C[Redirect to Login]
    B -->|Authenticated| D{Permission Check}
    D -->|Not Admin| E[403 Forbidden]
    D -->|Admin Role| F[CRUD Operation]
    F --> G[Student Model]
    G --> H[Database]
    F --> I[Template Rendering]
    I --> J[Response to User]
```

## Sequence Diagrams

### Main Workflow: Create Student

```mermaid
sequenceDiagram
    participant U as Admin User
    participant V as View (student_create)
    participant F as StudentForm
    participant M as Student Model
    participant DB as Database
    
    U->>V: GET /students/create/
    V->>V: Check @role_required(ROLE_ADMIN)
    V->>F: Initialize empty form
    F-->>V: Return form instance
    V-->>U: Render create template with form
    
    U->>V: POST /students/create/ (form data)
    V->>V: Check @role_required(ROLE_ADMIN)
    V->>F: Validate form data
    alt Form Valid
        F->>M: Create Student instance
        M->>DB: Save to database
        DB-->>M: Success
        M-->>F: Return student instance
        F-->>V: Form saved successfully
        V-->>U: Redirect to student detail page
    else Form Invalid
        F-->>V: Return errors
        V-->>U: Re-render form with errors
    end
```


### Update Student Workflow

```mermaid
sequenceDiagram
    participant U as Admin User
    participant V as View (student_edit)
    participant F as StudentForm
    participant M as Student Model
    participant DB as Database
    
    U->>V: GET /students/<pk>/edit/
    V->>V: Check @role_required(ROLE_ADMIN)
    V->>M: get_object_or_404(pk)
    M->>DB: Query student
    DB-->>M: Return student or 404
    M-->>V: Student instance
    V->>F: Initialize form with instance
    F-->>V: Return pre-filled form
    V-->>U: Render edit template with form
    
    U->>V: POST /students/<pk>/edit/ (updated data)
    V->>V: Check @role_required(ROLE_ADMIN)
    V->>M: get_object_or_404(pk)
    M-->>V: Student instance
    V->>F: Validate form with updated data
    alt Form Valid
        F->>M: Update Student instance
        M->>DB: Save changes
        DB-->>M: Success
        M-->>F: Return updated student
        F-->>V: Form saved successfully
        V-->>U: Redirect to student detail page
    else Form Invalid
        F-->>V: Return errors
        V-->>U: Re-render form with errors
    end
```


### Delete Student Workflow

```mermaid
sequenceDiagram
    participant U as Admin User
    participant V as View (student_delete)
    participant M as Student Model
    participant DB as Database
    
    U->>V: GET /students/<pk>/delete/
    V->>V: Check @role_required(ROLE_ADMIN)
    V->>M: get_object_or_404(pk)
    M->>DB: Query student
    DB-->>M: Return student or 404
    M-->>V: Student instance
    V-->>U: Render delete confirmation template
    
    U->>V: POST /students/<pk>/delete/ (confirmation)
    V->>V: Check @role_required(ROLE_ADMIN)
    V->>M: get_object_or_404(pk)
    M-->>V: Student instance
    V->>M: Call student.delete()
    M->>DB: DELETE FROM students WHERE id=<pk>
    DB-->>M: Success
    M-->>V: Deletion confirmed
    V-->>U: Redirect to student list with success message
```

## Components and Interfaces

### Component 1: StudentForm (Django Form)

**Purpose**: Valider et nettoyer les données d'entrée pour la création et la modification d'élèves

**Interface**:
```python
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['internal_code', 'first_name', 'last_name', 'birth_year', 'level', 'class_name']
        widgets = {
            'internal_code': forms.TextInput(attrs={'placeholder': 'Ex: 2024-001'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Nom de famille'}),
            'birth_year': forms.NumberInput(attrs={'min': 2005, 'max': 2014}),
            'level': forms.Select(),
            'class_name': forms.TextInput(attrs={'placeholder': 'Ex: 7ème A'}),
        }
        labels = {
            'internal_code': 'Code interne',
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'birth_year': 'Année de naissance',
            'level': 'Niveau',
            'class_name': 'Classe',
        }

    def clean_internal_code(self) -> str:
        """Validate internal_code format and uniqueness"""
        pass
    
    def clean_birth_year(self) -> int:
        """Validate birth_year is within valid range for students (10-18 years old)"""
        pass
```

**Responsibilities**:
- Valider le format et l'unicité du code interne
- Vérifier que l'année de naissance correspond à un élève de 10-18 ans
- Assurer que tous les champs requis sont remplis
- Fournir des messages d'erreur en français

### Component 2: CRUD Views (Django Views)

**Purpose**: Gérer les opérations CRUD avec contrôle d'accès par rôle

**Interface**:
```python
@role_required(*ROLE_ADMIN)
def student_create(request: HttpRequest) -> HttpResponse:
    """Create a new student (admin only)"""
    pass

@role_required(*ROLE_ADMIN)
def student_edit(request: HttpRequest, pk: int) -> HttpResponse:
    """Edit an existing student (admin only)"""
    pass

@role_required(*ROLE_ADMIN)
def student_delete(request: HttpRequest, pk: int) -> HttpResponse:
    """Delete a student (admin only)"""
    pass
```

**Responsibilities**:
- Vérifier les permissions (rôle ADMIN uniquement)
- Gérer les requêtes GET (affichage du formulaire) et POST (traitement)
- Rediriger vers les pages appropriées après succès
- Afficher des messages de confirmation ou d'erreur
- Gérer les erreurs 404 pour les élèves inexistants


### Component 3: URL Routing Configuration

**Purpose**: Définir les routes URL pour les opérations CRUD

**Interface**:
```python
urlpatterns = [
    path("", views.student_list, name="list"),
    path("create/", views.student_create, name="create"),
    path("<int:pk>/", views.student_detail, name="detail"),
    path("<int:pk>/edit/", views.student_edit, name="edit"),
    path("<int:pk>/delete/", views.student_delete, name="delete"),
]
```

**Responsibilities**:
- Mapper les URLs aux vues correspondantes
- Capturer les paramètres de route (pk)
- Fournir des noms de routes pour le reverse URL routing

### Component 4: Templates (HTML Views)

**Purpose**: Afficher les interfaces utilisateur pour chaque opération CRUD

**Templates requis**:
- `templates/students/create.html` - Formulaire de création
- `templates/students/edit.html` - Formulaire de modification
- `templates/students/delete.html` - Page de confirmation de suppression
- `templates/students/list.html` - Liste des élèves (mise à jour avec lien "Créer")

**Responsibilities**:
- Afficher les formulaires avec les champs appropriés
- Afficher les messages d'erreur de validation
- Fournir des liens de navigation cohérents
- Afficher les confirmations de suppression


## Data Models

### Model: Student (Existing)

```python
class Student(models.Model):
    internal_code: str  # CharField(max_length=32, unique=True)
    first_name: str     # CharField(max_length=80)
    last_name: str      # CharField(max_length=80)
    birth_year: int     # PositiveSmallIntegerField
    level: str          # CharField(choices=Level.choices)
    class_name: str     # CharField(max_length=40)
    created_at: datetime  # DateTimeField(auto_now_add=True)
```

**Validation Rules**:
- `internal_code`: Doit être unique, maximum 32 caractères, non vide
- `first_name`: Maximum 80 caractères, non vide
- `last_name`: Maximum 80 caractères, non vide
- `birth_year`: Entier positif, doit correspondre à un âge entre 10 et 18 ans (2006-2014 pour l'année 2024)
- `level`: Doit être soit "college" soit "lycee"
- `class_name`: Maximum 40 caractères, non vide

## Main Algorithm/Workflow

```mermaid
sequenceDiagram
    participant Browser
    participant URLRouter
    participant Decorator
    participant View
    participant Form
    participant Model
    participant Database
    participant Template
    
    Browser->>URLRouter: HTTP Request
    URLRouter->>View: Route to appropriate view
    View->>Decorator: @role_required(ROLE_ADMIN)
    Decorator->>Decorator: Check user.role == 'admin'
    alt Not Admin
        Decorator-->>Browser: 403 Forbidden
    else Admin
        Decorator->>View: Continue execution
        alt GET Request
            View->>Form: Create form instance
            Form-->>View: Return form
            View->>Template: Render with form
            Template-->>Browser: HTML Response
        else POST Request
            View->>Form: Validate submitted data
            alt Valid Data
                Form->>Model: Save/Update/Delete
                Model->>Database: Execute query
                Database-->>Model: Success
                Model-->>View: Operation complete
                View-->>Browser: Redirect with success message
            else Invalid Data
                Form-->>View: Return errors
                View->>Template: Render with errors
                Template-->>Browser: HTML Response with errors
            end
        end
    end
```


## Core Interfaces/Types

```python
from typing import Protocol, Optional
from django.http import HttpRequest, HttpResponse
from django.forms import ModelForm

class StudentCRUDView(Protocol):
    """Protocol defining the interface for student CRUD views"""
    
    def __call__(self, request: HttpRequest, pk: Optional[int] = None) -> HttpResponse:
        """Handle HTTP request and return response"""
        ...

class StudentFormProtocol(Protocol):
    """Protocol defining the interface for student form"""
    
    def is_valid(self) -> bool:
        """Validate form data"""
        ...
    
    def save(self, commit: bool = True) -> Student:
        """Save form data to database"""
        ...
    
    @property
    def errors(self) -> dict:
        """Return validation errors"""
        ...

# Type aliases for clarity
StudentPK = int
ViewContext = dict[str, any]
FormData = dict[str, any]
```

## Key Functions with Formal Specifications

### Function 1: student_create()

```python
@role_required(*ROLE_ADMIN)
def student_create(request: HttpRequest) -> HttpResponse:
    """
    Create a new student record
    
    Args:
        request: HTTP request object containing user authentication and form data
    
    Returns:
        HttpResponse: Rendered form (GET) or redirect to detail page (POST success)
    """
    pass
```

**Preconditions:**
- User is authenticated (`request.user.is_authenticated == True`)
- User has role 'admin' (`request.user.role == Role.ADMIN`)
- If POST request: form data is present in `request.POST`

**Postconditions:**
- If GET request: Returns HttpResponse with empty form
- If POST request with valid data:
  - New Student record exists in database
  - Returns redirect to student detail page
  - Success message added to messages framework
- If POST request with invalid data:
  - No new Student record created
  - Returns HttpResponse with form containing errors
  - No database modifications occur

**Loop Invariants:** N/A (no loops in main function body)


### Function 2: student_edit()

```python
@role_required(*ROLE_ADMIN)
def student_edit(request: HttpRequest, pk: int) -> HttpResponse:
    """
    Edit an existing student record
    
    Args:
        request: HTTP request object containing user authentication and form data
        pk: Primary key of the student to edit
    
    Returns:
        HttpResponse: Rendered form with student data (GET) or redirect (POST success)
    
    Raises:
        Http404: If student with given pk does not exist
    """
    pass
```

**Preconditions:**
- User is authenticated and has role 'admin'
- `pk` is a positive integer
- If POST request: form data is present in `request.POST`

**Postconditions:**
- If student does not exist: Raises Http404
- If GET request: Returns HttpResponse with form pre-filled with student data
- If POST request with valid data:
  - Student record updated in database
  - Returns redirect to student detail page
  - Success message added to messages framework
- If POST request with invalid data:
  - Student record unchanged in database
  - Returns HttpResponse with form containing errors

**Loop Invariants:** N/A

### Function 3: student_delete()

```python
@role_required(*ROLE_ADMIN)
def student_delete(request: HttpRequest, pk: int) -> HttpResponse:
    """
    Delete a student record with confirmation
    
    Args:
        request: HTTP request object
        pk: Primary key of the student to delete
    
    Returns:
        HttpResponse: Confirmation page (GET) or redirect to list (POST success)
    
    Raises:
        Http404: If student with given pk does not exist
    """
    pass
```

**Preconditions:**
- User is authenticated and has role 'admin'
- `pk` is a positive integer

**Postconditions:**
- If student does not exist: Raises Http404
- If GET request: Returns HttpResponse with delete confirmation page
- If POST request:
  - Student record deleted from database
  - All related records handled according to model relationships
  - Returns redirect to student list page
  - Success message added to messages framework

**Loop Invariants:** N/A


### Function 4: StudentForm.clean_internal_code()

```python
def clean_internal_code(self) -> str:
    """
    Validate internal_code format and uniqueness
    
    Returns:
        str: Cleaned internal_code value
    
    Raises:
        ValidationError: If code is empty, already exists, or invalid format
    """
    pass
```

**Preconditions:**
- `self.cleaned_data['internal_code']` exists and is a string
- Form has been bound with data

**Postconditions:**
- Returns cleaned internal_code string (stripped of whitespace)
- If code already exists and this is a create operation: Raises ValidationError
- If code is empty or whitespace only: Raises ValidationError
- Code uniqueness check excludes current instance during edit operations

**Loop Invariants:** N/A

### Function 5: StudentForm.clean_birth_year()

```python
def clean_birth_year(self) -> int:
    """
    Validate birth_year is within valid range for students (10-18 years old)
    
    Returns:
        int: Validated birth_year
    
    Raises:
        ValidationError: If birth_year results in age outside 10-18 range
    """
    pass
```

**Preconditions:**
- `self.cleaned_data['birth_year']` exists and is an integer
- Form has been bound with data

**Postconditions:**
- Returns birth_year integer
- If calculated age < 10 or > 18: Raises ValidationError with French message
- Age calculation: `current_year - birth_year`
- Validation message in French: "L'âge doit être entre 10 et 18 ans."

**Loop Invariants:** N/A


## Algorithmic Pseudocode

### Main Processing Algorithm: Create Student

```python
def student_create(request: HttpRequest) -> HttpResponse:
    """
    INPUT: request (HttpRequest object)
    OUTPUT: HttpResponse (rendered form or redirect)
    """
    # Precondition: @role_required decorator has verified user.role == 'admin'
    
    if request.method == 'POST':
        # Step 1: Initialize form with POST data
        form = StudentForm(request.POST)
        
        # Step 2: Validate form data
        if form.is_valid():
            # Step 3: Save new student to database
            student = form.save()
            
            # Step 4: Add success message
            messages.success(
                request,
                f"L'élève {student.first_name} {student.last_name} a été créé avec succès."
            )
            
            # Step 5: Redirect to detail page
            return redirect('students:detail', pk=student.pk)
        # If form invalid, fall through to render form with errors
    
    else:  # GET request
        # Initialize empty form
        form = StudentForm()
    
    # Render template with form (either empty or with errors)
    context = {'form': form, 'title': 'Créer un élève'}
    return render(request, 'students/create.html', context)
```

**Preconditions:**
- User authenticated with role='admin' (enforced by decorator)
- request object is valid HttpRequest instance

**Postconditions:**
- POST with valid data: New student in database, redirect response returned
- POST with invalid data: No database changes, form with errors rendered
- GET: Empty form rendered

**Loop Invariants:** N/A


### Update Algorithm: Edit Student

```python
def student_edit(request: HttpRequest, pk: int) -> HttpResponse:
    """
    INPUT: request (HttpRequest), pk (student primary key)
    OUTPUT: HttpResponse (rendered form or redirect)
    RAISES: Http404 if student not found
    """
    # Step 1: Retrieve student or raise 404
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        # Step 2: Initialize form with POST data and existing instance
        form = StudentForm(request.POST, instance=student)
        
        # Step 3: Validate form data
        if form.is_valid():
            # Step 4: Update student in database
            updated_student = form.save()
            
            # Step 5: Add success message
            messages.success(
                request,
                f"L'élève {updated_student.first_name} {updated_student.last_name} a été modifié avec succès."
            )
            
            # Step 6: Redirect to detail page
            return redirect('students:detail', pk=updated_student.pk)
        # If form invalid, fall through to render form with errors
    
    else:  # GET request
        # Initialize form with existing student data
        form = StudentForm(instance=student)
    
    # Render template with form
    context = {'form': form, 'student': student, 'title': 'Modifier un élève'}
    return render(request, 'students/edit.html', context)
```

**Preconditions:**
- User authenticated with role='admin'
- pk is valid integer
- Student with pk exists in database (or Http404 raised)

**Postconditions:**
- POST with valid data: Student updated in database, redirect returned
- POST with invalid data: No database changes, form with errors rendered
- GET: Form pre-filled with student data rendered
- Student not found: Http404 exception raised

**Loop Invariants:** N/A


### Delete Algorithm: Delete Student

```python
def student_delete(request: HttpRequest, pk: int) -> HttpResponse:
    """
    INPUT: request (HttpRequest), pk (student primary key)
    OUTPUT: HttpResponse (confirmation page or redirect)
    RAISES: Http404 if student not found
    """
    # Step 1: Retrieve student or raise 404
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        # Step 2: Store student name for message
        student_name = f"{student.first_name} {student.last_name}"
        
        # Step 3: Delete student from database
        student.delete()
        
        # Step 4: Add success message
        messages.success(
            request,
            f"L'élève {student_name} a été supprimé avec succès."
        )
        
        # Step 5: Redirect to list page
        return redirect('students:list')
    
    else:  # GET request
        # Show confirmation page
        context = {'student': student, 'title': 'Supprimer un élève'}
        return render(request, 'students/delete.html', context)
```

**Preconditions:**
- User authenticated with role='admin'
- pk is valid integer
- Student with pk exists in database (or Http404 raised)

**Postconditions:**
- POST: Student deleted from database, redirect to list with success message
- GET: Confirmation page rendered with student details
- Student not found: Http404 exception raised
- Related records handled according to model CASCADE/PROTECT/SET_NULL settings

**Loop Invariants:** N/A


### Validation Algorithm: clean_birth_year

```python
def clean_birth_year(self) -> int:
    """
    INPUT: self.cleaned_data['birth_year'] (int)
    OUTPUT: validated birth_year (int)
    RAISES: ValidationError if age out of range
    """
    # Step 1: Extract birth year from cleaned data
    birth_year = self.cleaned_data.get('birth_year')
    
    if birth_year is None:
        raise ValidationError("L'année de naissance est requise.")
    
    # Step 2: Calculate current year
    from datetime import date
    current_year = date.today().year
    
    # Step 3: Calculate approximate age
    age = current_year - birth_year
    
    # Step 4: Validate age range (10-18 years for students)
    if age < 10:
        raise ValidationError(
            f"L'année de naissance {birth_year} correspond à un âge de {age} ans. "
            "L'âge doit être entre 10 et 18 ans."
        )
    
    if age > 18:
        raise ValidationError(
            f"L'année de naissance {birth_year} correspond à un âge de {age} ans. "
            "L'âge doit être entre 10 et 18 ans."
        )
    
    # Step 5: Return validated birth year
    return birth_year
```

**Preconditions:**
- Form has been bound with data
- `birth_year` field exists in form data

**Postconditions:**
- Returns birth_year if age ∈ [10, 18]
- Raises ValidationError with French message if age < 10 or age > 18
- Error message includes actual age and birth year for clarity

**Loop Invariants:** N/A


### Validation Algorithm: clean_internal_code

```python
def clean_internal_code(self) -> str:
    """
    INPUT: self.cleaned_data['internal_code'] (str)
    OUTPUT: validated and cleaned internal_code (str)
    RAISES: ValidationError if code invalid or duplicate
    """
    # Step 1: Extract and strip whitespace
    code = self.cleaned_data.get('internal_code', '').strip()
    
    # Step 2: Check if code is empty
    if not code:
        raise ValidationError("Le code interne est requis.")
    
    # Step 3: Check uniqueness
    # Exclude current instance during edit operations
    queryset = Student.objects.filter(internal_code=code)
    
    if self.instance and self.instance.pk:
        # Edit mode: exclude current student from uniqueness check
        queryset = queryset.exclude(pk=self.instance.pk)
    
    if queryset.exists():
        raise ValidationError(
            f"Le code interne '{code}' est déjà utilisé par un autre élève."
        )
    
    # Step 4: Return cleaned code
    return code
```

**Preconditions:**
- Form has been bound with data
- `internal_code` field exists in form data
- `self.instance` is set (Student instance or None)

**Postconditions:**
- Returns cleaned internal_code (whitespace stripped) if unique
- Raises ValidationError if code is empty or already exists
- During edit: current student excluded from uniqueness check
- Uniqueness check is case-sensitive (Django default)

**Loop Invariants:** N/A


## Example Usage

### Example 1: Creating a new student (Admin user)

```python
# URL: POST /students/create/
# User: Admin with role='admin'

# Request data
POST_data = {
    'internal_code': '2024-042',
    'first_name': 'Amira',
    'last_name': 'Ben Salem',
    'birth_year': 2010,
    'level': 'college',
    'class_name': '8ème B'
}

# View processing
form = StudentForm(POST_data)
if form.is_valid():
    student = form.save()
    # Result: Student created with pk=42
    # Redirect to: /students/42/
    # Message: "L'élève Amira Ben Salem a été créé avec succès."
```

### Example 2: Editing an existing student

```python
# URL: POST /students/42/edit/
# User: Admin with role='admin'

student = get_object_or_404(Student, pk=42)
# Current: class_name='8ème B'

POST_data = {
    'internal_code': '2024-042',
    'first_name': 'Amira',
    'last_name': 'Ben Salem',
    'birth_year': 2010,
    'level': 'college',
    'class_name': '9ème A'  # Updated
}

form = StudentForm(POST_data, instance=student)
if form.is_valid():
    updated_student = form.save()
    # Result: Student updated, class_name now '9ème A'
    # Redirect to: /students/42/
    # Message: "L'élève Amira Ben Salem a été modifié avec succès."
```

### Example 3: Deleting a student

```python
# URL: GET /students/42/delete/
# User: Admin with role='admin'

student = get_object_or_404(Student, pk=42)
# Shows confirmation page with student details

# User confirms deletion
# URL: POST /students/42/delete/

student_name = f"{student.first_name} {student.last_name}"
student.delete()
# Result: Student removed from database
# Redirect to: /students/
# Message: "L'élève Amira Ben Salem a été supprimé avec succès."
```


### Example 4: Permission denied (Non-admin user)

```python
# URL: GET /students/create/
# User: Operator with role='operator'

# Decorator @role_required(*ROLE_ADMIN) checks user role
if request.user.role not in ROLE_ADMIN:
    raise PermissionDenied("Rôle 'Opérateur (Enseignant)' non autorisé.")

# Result: HTTP 403 Forbidden
# User sees: 403.html template with access denied message
```

### Example 5: Validation error - Birth year out of range

```python
# URL: POST /students/create/

POST_data = {
    'internal_code': '2024-043',
    'first_name': 'Mohamed',
    'last_name': 'Trabelsi',
    'birth_year': 2000,  # Age would be 24
    'level': 'lycee',
    'class_name': 'Terminale'
}

form = StudentForm(POST_data)
form.is_valid()  # Returns False

# form.errors contains:
# {
#     'birth_year': [
#         "L'année de naissance 2000 correspond à un âge de 24 ans. "
#         "L'âge doit être entre 10 et 18 ans."
#     ]
# }

# Result: Form re-rendered with error message
# No database changes
```

### Example 6: Validation error - Duplicate internal code

```python
# Existing student with internal_code='2024-042'

POST_data = {
    'internal_code': '2024-042',  # Already exists
    'first_name': 'Salma',
    'last_name': 'Mansour',
    'birth_year': 2011,
    'level': 'college',
    'class_name': '7ème C'
}

form = StudentForm(POST_data)
form.is_valid()  # Returns False

# form.errors contains:
# {
#     'internal_code': [
#         "Le code interne '2024-042' est déjà utilisé par un autre élève."
#     ]
# }

# Result: Form re-rendered with error message
# No database changes
```


## Correctness Properties

### Property 1: Authorization Invariant
```python
# ∀ request, operation ∈ {create, edit, delete}:
#   operation(request) executes ⟹ request.user.role == 'admin'

def test_property_admin_only_operations():
    """Only admin users can perform CUD operations"""
    for operation in [student_create, student_edit, student_delete]:
        for role in [Role.OPERATOR, Role.SUPERVISOR]:
            user = User(role=role)
            request = create_request(user=user)
            # Property: Non-admin access raises PermissionDenied
            assert_raises(PermissionDenied, operation, request)
```

### Property 2: Data Integrity - Unique Internal Code
```python
# ∀ s1, s2 ∈ Students:
#   s1.pk ≠ s2.pk ⟹ s1.internal_code ≠ s2.internal_code

def test_property_unique_internal_code():
    """No two students can have the same internal_code"""
    student1 = Student.objects.create(internal_code='CODE-001', ...)
    
    # Property: Creating duplicate code raises IntegrityError
    with pytest.raises(IntegrityError):
        Student.objects.create(internal_code='CODE-001', ...)
```

### Property 3: Age Range Validation
```python
# ∀ student ∈ Students:
#   10 ≤ (current_year - student.birth_year) ≤ 18

def test_property_age_range():
    """All students must be between 10 and 18 years old"""
    from datetime import date
    current_year = date.today().year
    
    for birth_year in [current_year - 9, current_year - 19]:
        form = StudentForm({'birth_year': birth_year, ...})
        # Property: Invalid age prevents form validation
        assert not form.is_valid()
        assert 'birth_year' in form.errors
```

### Property 4: Successful Create ⟹ Redirect
```python
# ∀ valid_data:
#   response = student_create(POST(valid_data))
#   ⟹ response.status_code == 302 ∧ Student.objects.filter(internal_code=valid_data.code).exists()

def test_property_create_redirect():
    """Successful creation redirects and creates database record"""
    initial_count = Student.objects.count()
    response = student_create(create_post_request(valid_data))
    
    # Property: Response is redirect
    assert response.status_code == 302
    # Property: New student exists in database
    assert Student.objects.count() == initial_count + 1
```


### Property 5: Delete ⟹ Record Removed
```python
# ∀ pk ∈ existing_students:
#   student_delete(POST, pk) executes
#   ⟹ ¬Student.objects.filter(pk=pk).exists()

def test_property_delete_removes_record():
    """Successful deletion removes student from database"""
    student = Student.objects.create(...)
    pk = student.pk
    
    response = student_delete(create_post_request(), pk)
    
    # Property: Student no longer exists
    assert not Student.objects.filter(pk=pk).exists()
    # Property: Response redirects to list
    assert response.status_code == 302
    assert response.url == reverse('students:list')
```

### Property 6: Invalid Form ⟹ No Database Changes
```python
# ∀ invalid_data:
#   initial_state = database_snapshot()
#   student_create(POST(invalid_data))
#   ⟹ database_snapshot() == initial_state

def test_property_invalid_no_changes():
    """Invalid form submission makes no database changes"""
    initial_students = list(Student.objects.all())
    invalid_data = {'birth_year': 2000, ...}  # Invalid age
    
    response = student_create(create_post_request(invalid_data))
    
    # Property: No new students created
    assert list(Student.objects.all()) == initial_students
    # Property: Form re-rendered (status 200)
    assert response.status_code == 200
```

### Property 7: Edit Preserves Non-Modified Fields
```python
# ∀ student, field ∉ updated_fields:
#   original_value = getattr(student, field)
#   student_edit(POST(partial_data), student.pk)
#   student.refresh_from_db()
#   ⟹ getattr(student, field) == original_value

def test_property_edit_preserves_fields():
    """Editing preserves fields not in the update"""
    student = Student.objects.create(
        internal_code='CODE-001',
        first_name='Ahmed',
        class_name='7ème A',
        ...
    )
    
    # Update only class_name
    update_data = {
        'internal_code': 'CODE-001',
        'first_name': 'Ahmed',  # Unchanged
        'class_name': '8ème A',  # Changed
        ...
    }
    
    student_edit(create_post_request(update_data), student.pk)
    student.refresh_from_db()
    
    # Property: Other fields preserved
    assert student.first_name == 'Ahmed'
    assert student.internal_code == 'CODE-001'
    # Property: Updated field changed
    assert student.class_name == '8ème A'
```


## Error Handling

### Error Scenario 1: Unauthorized Access (Non-Admin User)

**Condition**: User with role 'operator' or 'supervisor' attempts to access create/edit/delete views

**Response**: 
- `@role_required` decorator raises `PermissionDenied` exception
- Django catches exception and returns HTTP 403 Forbidden

**Recovery**:
- User sees `templates/403.html` with message explaining access is restricted
- User can navigate back to authorized pages via navigation menu
- No database changes occur

**Implementation**:
```python
@role_required(*ROLE_ADMIN)  # Raises PermissionDenied if not admin
def student_create(request):
    # Only executed if user is admin
    pass
```

### Error Scenario 2: Student Not Found (404)

**Condition**: User attempts to edit or delete a student with non-existent pk

**Response**:
- `get_object_or_404()` raises `Http404` exception
- Django returns HTTP 404 Not Found

**Recovery**:
- User sees 404 error page
- User can navigate to student list to find valid students
- No database changes occur

**Implementation**:
```python
student = get_object_or_404(Student, pk=pk)
# Raises Http404 if student doesn't exist
```

### Error Scenario 3: Validation Error - Duplicate Internal Code

**Condition**: User submits form with internal_code that already exists

**Response**:
- `StudentForm.clean_internal_code()` raises `ValidationError`
- Form's `is_valid()` returns `False`
- Error added to `form.errors['internal_code']`

**Recovery**:
- Form re-rendered with error message: "Le code interne '{code}' est déjà utilisé par un autre élève."
- User can correct the internal_code and resubmit
- No database changes occur
- All other valid field values preserved in form


### Error Scenario 4: Validation Error - Invalid Age Range

**Condition**: User submits birth_year resulting in age < 10 or > 18

**Response**:
- `StudentForm.clean_birth_year()` raises `ValidationError`
- Form's `is_valid()` returns `False`
- Error added to `form.errors['birth_year']`

**Recovery**:
- Form re-rendered with detailed error message showing calculated age
- Example: "L'année de naissance 2000 correspond à un âge de 24 ans. L'âge doit être entre 10 et 18 ans."
- User can correct the birth_year and resubmit
- No database changes occur

### Error Scenario 5: Database Integrity Error

**Condition**: Unexpected database constraint violation (e.g., database-level unique constraint)

**Response**:
- Database raises `IntegrityError`
- Django propagates exception
- If in DEBUG mode: detailed error page
- If in production: HTTP 500 Internal Server Error

**Recovery**:
- Transaction rolled back automatically
- No partial database changes
- User should retry or contact administrator
- Error logged for debugging

**Implementation Note**: Should not occur in normal operation due to form validation, but provides safety net

### Error Scenario 6: Missing Required Fields

**Condition**: User submits form with empty required fields

**Response**:
- Django's form validation marks fields as required
- Form's `is_valid()` returns `False`
- Errors added to `form.errors` for each missing field

**Recovery**:
- Form re-rendered with error messages in French
- Example: "Ce champ est requis."
- User fills in required fields and resubmits
- No database changes occur


## Testing Strategy

### Unit Testing Approach

**Test Coverage Areas**:
1. **Form Validation Tests**
   - Test `clean_internal_code()` with valid, duplicate, and empty codes
   - Test `clean_birth_year()` with valid ages (10-18) and invalid ages (< 10, > 18)
   - Test all field validators (max_length, required, choices)
   - Test form initialization with and without instance

2. **View Logic Tests**
   - Test each view (create, edit, delete) with GET and POST requests
   - Test permission checks with each role (operator, supervisor, admin)
   - Test redirect behavior after successful operations
   - Test form rendering with errors
   - Test 404 handling for non-existent students

3. **Model Tests**
   - Test Student model creation
   - Test uniqueness constraint on internal_code
   - Test `__str__()` representation
   - Test `age_approx` property calculation

**Key Test Cases**:
```python
# Form validation tests
def test_form_valid_data()
def test_form_duplicate_internal_code()
def test_form_invalid_age_too_young()
def test_form_invalid_age_too_old()
def test_form_empty_required_fields()

# Permission tests
def test_create_requires_admin_role()
def test_edit_requires_admin_role()
def test_delete_requires_admin_role()
def test_operator_cannot_access_crud()
def test_supervisor_cannot_access_crud()

# View behavior tests
def test_create_get_renders_form()
def test_create_post_valid_creates_student()
def test_create_post_invalid_shows_errors()
def test_edit_get_prefills_form()
def test_edit_post_valid_updates_student()
def test_delete_get_shows_confirmation()
def test_delete_post_removes_student()
def test_edit_nonexistent_returns_404()
def test_delete_nonexistent_returns_404()
```


### Property-Based Testing Approach

**Property Test Library**: Hypothesis (Python standard for Django)

**Property Tests to Implement**:

1. **Property: Authorization is Always Enforced**
```python
@given(user_role=st.sampled_from([Role.OPERATOR, Role.SUPERVISOR]))
def test_non_admin_always_denied(user_role):
    """Non-admin users are always denied access to CRUD operations"""
    user = User(role=user_role)
    request = RequestFactory().get('/students/create/')
    request.user = user
    
    with pytest.raises(PermissionDenied):
        student_create(request)
```

2. **Property: Valid Forms Always Save**
```python
@given(
    internal_code=st.text(min_size=1, max_size=32, alphabet=st.characters(blacklist_categories=['Cc', 'Cs'])),
    first_name=st.text(min_size=1, max_size=80),
    last_name=st.text(min_size=1, max_size=80),
    birth_year=st.integers(min_value=date.today().year - 18, max_value=date.today().year - 10),
    level=st.sampled_from(['college', 'lycee']),
    class_name=st.text(min_size=1, max_size=40)
)
def test_valid_data_always_creates_student(internal_code, first_name, last_name, birth_year, level, class_name):
    """Any valid data successfully creates a student"""
    assume(not Student.objects.filter(internal_code=internal_code).exists())
    
    form = StudentForm({
        'internal_code': internal_code,
        'first_name': first_name,
        'last_name': last_name,
        'birth_year': birth_year,
        'level': level,
        'class_name': class_name
    })
    
    assert form.is_valid()
    student = form.save()
    assert Student.objects.filter(pk=student.pk).exists()
```

3. **Property: Invalid Ages Always Rejected**
```python
@given(birth_year=st.integers(min_value=1900, max_value=date.today().year - 19) | 
                  st.integers(min_value=date.today().year - 9, max_value=date.today().year))
def test_invalid_age_always_rejected(birth_year):
    """Birth years resulting in age < 10 or > 18 are always rejected"""
    form = StudentForm({
        'internal_code': 'TEST-001',
        'first_name': 'Test',
        'last_name': 'Student',
        'birth_year': birth_year,
        'level': 'college',
        'class_name': 'Test'
    })
    
    assert not form.is_valid()
    assert 'birth_year' in form.errors
```


4. **Property: Duplicate Codes Always Rejected**
```python
@given(
    code=st.text(min_size=1, max_size=32),
    student_data=st.fixed_dictionaries({
        'first_name': st.text(min_size=1, max_size=80),
        'last_name': st.text(min_size=1, max_size=80),
        'birth_year': st.integers(min_value=date.today().year - 18, max_value=date.today().year - 10),
        'level': st.sampled_from(['college', 'lycee']),
        'class_name': st.text(min_size=1, max_size=40)
    })
)
def test_duplicate_codes_always_rejected(code, student_data):
    """Creating a student with an existing internal_code is always rejected"""
    # Create first student
    Student.objects.create(internal_code=code, **student_data)
    
    # Attempt to create second student with same code
    form = StudentForm({
        'internal_code': code,
        'first_name': 'Different',
        'last_name': 'Student',
        'birth_year': date.today().year - 15,
        'level': 'college',
        'class_name': 'Test'
    })
    
    assert not form.is_valid()
    assert 'internal_code' in form.errors
```

5. **Property: Successful Delete Always Removes Record**
```python
@given(student_data=st.fixed_dictionaries({
    'internal_code': st.text(min_size=1, max_size=32),
    'first_name': st.text(min_size=1, max_size=80),
    'last_name': st.text(min_size=1, max_size=80),
    'birth_year': st.integers(min_value=date.today().year - 18, max_value=date.today().year - 10),
    'level': st.sampled_from(['college', 'lycee']),
    'class_name': st.text(min_size=1, max_size=40)
}))
def test_delete_always_removes(student_data):
    """Deleting a student always removes it from the database"""
    student = Student.objects.create(**student_data)
    pk = student.pk
    
    student.delete()
    
    assert not Student.objects.filter(pk=pk).exists()
```

### Integration Testing Approach

**Integration Test Areas**:
1. **End-to-End CRUD Workflows**
   - Complete create → view → edit → delete cycle
   - Test with actual HTTP requests using Django test client
   - Verify messages framework integration
   - Test URL routing and reverse URL generation

2. **Template Rendering Integration**
   - Test form rendering in templates
   - Test error message display
   - Test navigation links between CRUD pages
   - Test CSRF token inclusion

3. **Database Transaction Integration**
   - Test rollback on validation errors
   - Test cascade delete behavior with related records
   - Test concurrent access scenarios (if applicable)


**Integration Test Cases**:
```python
def test_integration_full_crud_cycle()
def test_integration_create_with_messages()
def test_integration_edit_preserves_relations()
def test_integration_delete_with_related_records()
def test_integration_form_csrf_protection()
def test_integration_url_routing_all_operations()
```

## Performance Considerations

### Database Query Optimization

1. **List View Enhancement**
   - Current implementation loads all students without pagination
   - **Recommendation**: Add pagination for large datasets (100+ students)
   - Use `Paginator` class with page size of 25-50 students

2. **Single Object Lookups**
   - Use `get_object_or_404()` for efficient single record retrieval
   - Already optimized with primary key lookups (O(1) with index)

3. **Form Validation Queries**
   - Uniqueness check on internal_code uses indexed field (unique=True)
   - Efficient query: `Student.objects.filter(internal_code=code).exists()`
   - Consider adding `select_for_update()` if concurrent edits are common

### Form Performance

1. **Widget Rendering**
   - Use simple widgets (TextInput, NumberInput, Select)
   - Avoid complex JavaScript-heavy widgets for this use case

2. **Validation Efficiency**
   - Field validators run in order
   - Early termination on first error for better UX
   - Database uniqueness check only runs if other validations pass

### Template Rendering

1. **Keep Templates Simple**
   - Minimize template logic
   - Use template inheritance (extends base.html)
   - Avoid N+1 queries in list view (already optimized, no relations loaded)


### Expected Performance Characteristics

- **Create Operation**: < 100ms (single INSERT query + validation)
- **Edit Operation**: < 150ms (1 SELECT + 1 UPDATE query + validation)
- **Delete Operation**: < 100ms (1 SELECT + 1 DELETE query)
- **List View**: < 200ms for up to 1000 students (single SELECT query)

## Security Considerations

### Authentication and Authorization

1. **Role-Based Access Control (RBAC)**
   - All CUD operations protected by `@role_required(*ROLE_ADMIN)` decorator
   - Decorator checks `request.user.role == Role.ADMIN` before execution
   - Non-admin users receive HTTP 403 Forbidden
   - Authorization check happens at view level (defense in depth)

2. **Authentication Required**
   - `@login_required` automatically applied via `@role_required` decorator
   - Unauthenticated users redirected to login page
   - Session-based authentication using Django's built-in system

### Input Validation and Sanitization

1. **Form Validation**
   - All input validated through Django forms (automatic escaping)
   - Field-level validation (max_length, required, choices)
   - Custom validation for business rules (age range, uniqueness)
   - Django ORM prevents SQL injection by using parameterized queries

2. **XSS Prevention**
   - Django templates auto-escape output by default
   - All user input rendered through templates ({{ variable }})
   - No use of `safe` filter or `mark_safe()` for user input

3. **CSRF Protection**
   - All POST forms include `{% csrf_token %}`
   - Django middleware validates CSRF token on POST requests
   - Missing or invalid token results in HTTP 403

### Data Integrity

1. **Database Constraints**
   - Unique constraint on `internal_code` (database level + form level)
   - Foreign key constraints prevent orphaned records
   - NOT NULL constraints on required fields

2. **Transaction Safety**
   - Django uses database transactions by default
   - Failed validation rolls back automatically
   - No partial updates in case of errors


### Audit and Logging

1. **Operation Tracking** (Recommended for Future Enhancement)
   - Consider adding audit log for student modifications
   - Track: who (user), what (action), when (timestamp), which student
   - Use existing `audit` app infrastructure if available

2. **Security Event Logging**
   - Failed authorization attempts (403 errors)
   - Failed authentication attempts (handled by Django)
   - Consider logging all admin CRUD operations for compliance

### Privacy Considerations

1. **Student Data Protection**
   - Student records contain personal information (name, age)
   - Access restricted to authenticated staff only
   - Modifications restricted to admin role only
   - Internal codes used for anonymization in other contexts (LLM integration)

2. **Data Minimization**
   - Form only exposes necessary fields for CRUD operations
   - No sensitive fields in URLs (use pk, not names)
   - Delete confirmation prevents accidental data loss

### Threat Mitigation

| Threat | Mitigation |
|--------|------------|
| Unauthorized access | `@role_required` decorator + session authentication |
| SQL Injection | Django ORM parameterized queries |
| XSS | Django auto-escaping templates |
| CSRF | Django CSRF middleware + tokens |
| Mass assignment | Django ModelForm with explicit field list |
| Privilege escalation | Role checked on every request (no client-side role storage) |
| Data tampering | Database constraints + form validation |

## Dependencies

### Django Framework Dependencies

1. **django.contrib.auth** (Built-in)
   - User authentication system
   - `@login_required` decorator
   - Session management

2. **django.contrib.messages** (Built-in)
   - Success/error message display
   - Used for user feedback after CRUD operations

3. **django.forms** (Built-in)
   - ModelForm for Student
   - Form validation and cleaning

4. **django.shortcuts** (Built-in)
   - `render()` - template rendering
   - `redirect()` - HTTP redirects
   - `get_object_or_404()` - safe object retrieval


### Project-Specific Dependencies

1. **accounts.decorators**
   - `role_required()` decorator
   - `ROLE_ADMIN` constant
   - Used for authorization checks

2. **accounts.models**
   - `User` model with `role` field
   - `Role` enum (OPERATOR, SUPERVISOR, ADMIN)
   - User authentication integration

3. **students.models**
   - `Student` model (existing)
   - Fields: internal_code, first_name, last_name, birth_year, level, class_name
   - No modifications needed to existing model

### Template Dependencies

1. **templates/base.html** (Existing)
   - Base template with navigation
   - Message display area
   - CSS styling framework

2. **templates/403.html** (Existing)
   - Permission denied error page
   - Used when non-admin attempts access

### External Libraries

**None required** - All functionality uses Django built-ins and existing project infrastructure

### File Structure

```
students/
├── models.py (existing, no changes needed)
├── forms.py (NEW - StudentForm)
├── views.py (UPDATE - add create, edit, delete views)
├── urls.py (UPDATE - add new routes)
└── admin.py (existing, no changes needed)

templates/students/
├── list.html (UPDATE - add "Créer" button for admins)
├── detail.html (UPDATE - add "Modifier" and "Supprimer" buttons for admins)
├── create.html (NEW - creation form)
├── edit.html (NEW - edit form)
└── delete.html (NEW - delete confirmation)
```

### Configuration Requirements

**No configuration changes required** - Feature uses existing:
- Authentication system (AUTH_USER_MODEL = "accounts.User")
- Template directories (BASE_DIR / "templates")
- Database configuration (SQLite)
- Message framework (already enabled)
- CSRF middleware (already enabled)
