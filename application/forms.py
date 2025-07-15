from django import forms
from django.contrib.auth.models import User
from django.forms import Form, MultipleChoiceField, ChoiceField
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *
from django.core.validators import RegexValidator

from home.models import *
from grantees.models import *
from django.forms import inlineformset_factory
import datetime
from django import forms


def generate_school_year_choices(years_back=25):
    current_year = datetime.date.today().year
    return [
        (f"{year}-{year + 1}", f"{year}-{year + 1}")
        for year in reversed(range(current_year - years_back, current_year + 1))
    ]

def generate_year_choices(years_back=10, years_forward=10):
    current_year = datetime.date.today().year
    return [
        (str(year), str(year))
        for year in reversed(range(current_year - years_back, current_year + years_forward + 1))
    ]

def get_semester_choices():
    semesters = EducGradeLevel.objects.exclude(semester__isnull=True).exclude(semester__exact='').values_list('semester', flat=True).distinct()
    return [(s, s) for s in semesters]





class AttachmentForm(forms.ModelForm):
    class Meta:
        model = Attachment
        fields = ['filename', 'attachment']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only make attachment required if it's a new instance (no file yet)
        if self.instance and self.instance.pk and self.instance.attachment:
            self.fields['attachment'].required = False

AttachmentFormSet = inlineformset_factory(
    Application,
    Attachment,
    form=AttachmentForm,
    extra=1,
    can_delete=True
)


class GranteeListForm(forms.Form):
    grantee = forms.ModelChoiceField(
        queryset=GranteeProfile.objects.all(),
        label="Grantee Name",
        widget=forms.Select(attrs={'class': 'form-control select2'}),
        required=False
    )
    application_status = forms.ModelChoiceField(
        queryset=AppStatus.objects.all(),
        label="Application Status",
        widget=forms.Select(attrs={'class': 'form-control select2'}),
        required=False
    )
    school = forms.ModelChoiceField(
        queryset=SchoolList.objects.all(),
        label="School",
        widget=forms.Select(attrs={'class': 'form-control select2'}),
        required=False
    )
    year_level = forms.ModelChoiceField(
        queryset=EducGradeLevel.objects.all(),
        label="Year Level",
        widget=forms.Select(attrs={'class': 'form-control select2'}),
        required=False
    )


class ApplicationLimitedForm(forms.ModelForm):
    program = forms.ModelChoiceField(
        queryset=Program.objects.all(),
        label="Program",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'style': 'width:100%',
        }),
        required=True
    )

    app_school = forms.ModelChoiceField(
        queryset=SchoolList.objects.all(),
        label="School",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'style': 'width:100%',
        }),
        required=True
    )

    date_applied = forms.DateField(
        label='Date Applied',
        required=True,
        widget=forms.DateInput(attrs={'class': 'form-control form-control-sm', 'type': 'date'}),
    )

    date_approved = forms.DateField(
        label='Date Approved',
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control form-control-sm', 'type': 'date'}),
    )

    schoolyr_applied = forms.ChoiceField(
        label='School Year Applied',
        choices=generate_school_year_choices(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm select2', 'style': 'width:100%'}),
    )

    schoolyr_approved = forms.ChoiceField(
        label='School Year Approved',
        choices=generate_school_year_choices(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm select2', 'style': 'width:100%'}),
    )

    educ_level = forms.ModelChoiceField(
        queryset=EducLevel.objects.all(),
        label="Educational Level",
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'style': 'width:100%',
            'id': 'id_educ_level',
        }),
    )

    educyr_level = forms.ModelChoiceField(
        queryset=EducGradeLevel.objects.none(),
        label="Year Level",
        required=True,
        widget=forms.Select(attrs={
            'class': 'fform-control form-control-sm border border-radius-md select2',
            'id': 'id_educyr_level',
            'style': 'width:100%',
        }),
    )

    semester = forms.ChoiceField(
        label="Semester",
        required=False,
        choices=[],
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_semester',
            'style': 'width:100%',
        }),
    )


    course = forms.CharField(
        label='Course',
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
    )

    gwa = forms.DecimalField(
        label='General Weighted Average',
        max_digits=5,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
        'class': 'form-control form-control-sm',
        'step': '0.01',    
        'min': '0',         
        'max': '100'      
    }),
    )

    y_e_t_graduate_col = forms.ChoiceField(
        label='Expected Year to Graduate',
        choices=generate_year_choices(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm select2'}),
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        self.fields['semester'].choices = get_semester_choices()

        def get_distinct_educyr_queryset(educ_level_id):
            grade_names = (
                EducGradeLevel.objects
                .filter(educ_level_id=educ_level_id)
                .values_list('educ_grade_level', flat=True)
                .distinct()
            )
            
            educyr_list = []
            for name in grade_names:
                obj = EducGradeLevel.objects.filter(
                    educ_level_id=educ_level_id, educ_grade_level=name
                ).first()
                if obj:
                    educyr_list.append(obj.id)
            return EducGradeLevel.objects.filter(id__in=educyr_list)

        
        if self.data.get('educ_level'):
            try:
                educ_level_id = int(self.data.get('educ_level'))
                self.fields['educyr_level'].queryset = get_distinct_educyr_queryset(educ_level_id)
            except (ValueError, TypeError):
                self.fields['educyr_level'].queryset = EducGradeLevel.objects.none()
        elif self.instance.pk and self.instance.educ_level:
            educ_level_id = self.instance.educ_level.id
            self.fields['educyr_level'].queryset = get_distinct_educyr_queryset(educ_level_id)
        else:
            self.fields['educyr_level'].queryset = EducGradeLevel.objects.none()

        
        self.fields['educyr_level'].label_from_instance = lambda obj: obj.educ_grade_level

        
        semester_val = None
        if 'educyr_level' in self.data:
            try:
                educyr_id = int(self.data.get('educyr_level'))
                educyr = EducGradeLevel.objects.get(id=educyr_id)
                semester_val = educyr.semester
            except (ValueError, TypeError, EducGradeLevel.DoesNotExist):
                pass
        elif self.instance.pk and self.instance.educyr_level:
            semester_val = self.instance.educyr_level.semester

        if semester_val and not self.data.get('semester'):
            self.fields['semester'].initial = semester_val




    class Meta:

        model = Application
        fields = [
            'program',
            'app_school',
            'date_applied',
            'date_approved',
            'schoolyr_applied',
            'schoolyr_approved',
            'educ_level',
            'educyr_level',
            'semester',
            'course',
            'gwa',
            'y_e_t_graduate_col',
        ]
