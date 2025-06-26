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






class AttachmentForm(forms.ModelForm):
    class Meta:
        model = Attachment
        fields = ['filename', 'attachment']

AttachmentFormSet = inlineformset_factory(
    Application,
    Attachment,
    form=AttachmentForm,
    extra=1,
    can_delete=True
)


class GranteeListForm(forms.Form):
  grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee Name Filter", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:60%;', }), required=False)
  grantee_status = forms.ModelChoiceField(queryset=GranteeStatus.objects.all(), label="Grantee Status Filter", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:60%;', }), required=False)


class ApplicationLimitedForm(forms.ModelForm):
    program = forms.ModelChoiceField(
        queryset=Program.objects.all(),
        label="Program",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm border border-radius-md select2',
            'style': 'width:100%;',
        }),
        required=True
    )

    app_school = forms.ModelChoiceField(
        queryset=SchoolList.objects.all(),
        label="School",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm border border-radius-md select2',
            'style': 'width:100%;',
        }),
        required=True
    )

    date_applied = forms.DateField(
        label='Date Applied',
        required=True,
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm border border-radius',
            'type': 'date'
        }),
    )

    date_approved = forms.DateField(
        label='Date Approved',
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm border border-radius',
            'type': 'date'
        }),
    )

    schoolyr_applied = forms.ChoiceField(
        label='School Year Applied',
        choices=[] + generate_school_year_choices(),
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm border border-radius-md select2',
            'style': 'width:100%;',
        }),
    )

    schoolyr_approved = forms.ChoiceField(
        label='School Year Approved',
        choices=generate_school_year_choices(),
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm border border-radius-md select2',
            'style': 'width:100%;',
        }),
    )

    educ_level = forms.ModelChoiceField(
        queryset=EducLevel.objects.all(),
        label="Educational Level",
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm border border-radius-md select2',
            'style': 'width:100%;',
            'id': 'id_educ_level',
        }),
    )

    educyr_level = forms.ChoiceField(
        choices=[], 
        label="Educational Year Level",
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_educyr_level',
            'style': 'width:100%;',
        }),
    )

    semester = forms.ChoiceField(
        choices=[] + SEMESTER_CHOICES,
        label="Semester",
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm border border-radius-md select2',
            'style': 'width:100%;',
            'id': 'id_semester',
        }),
    )


    course = forms.CharField(
        label='Course',
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius'}),
    )

    gwa = forms.DecimalField(
        label='General Weighted Average',
        max_digits=4,
        decimal_places=2,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius'}),
    )

    y_e_t_graduate_col = forms.ChoiceField(
        choices=[('', '---------')] + generate_year_choices(),
        label='Expected Year to Graduate',
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm select2'}),
    )

    # status = forms.ModelChoiceField(
    #     queryset=AppStatus.objects.all(),
    #     label="Status",
    #     widget=forms.Select(attrs={
    #         'class': 'form-control form-control-sm border border-radius-md select2',
    #         'style': 'width:100%;',
    #     }),
    #     required=False
    # )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        educ_level_id = None

        
        if self.data.get('educ_level'):
            educ_level_id = self.data.get('educ_level')
        
       
        elif self.instance and self.instance.educ_level:
            educ_level_id = self.instance.educ_level.id

        if educ_level_id:
            try:
                educ_level = EducLevel.objects.get(id=educ_level_id)
                name = educ_level.educ_level.lower().replace(" ", "")

                if 'elementary' in name:
                    choices = [(f'Grade {i}', f'Grade {i}') for i in range(1, 7)]
                elif 'highschool' in name:
                    choices = [(f'Grade {i}', f'Grade {i}') for i in range(7, 13)]
                elif 'college' in name:
                    choices = [
                        (f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year' if i == 3 else f'{i}th Year',
                        f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year' if i == 3 else f'{i}th Year')
                        for i in range(1, 7)
                    ]
                elif 'graduate' in name:
                    choices = [
                        (f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year',
                        f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year')
                        for i in range(1, 4)
                    ]
                elif 'tech' in name or 'voc' in name:
                    choices = [
                        (f'{i}st Year' if i == 1 else f'{i}nd Year',
                        f'{i}st Year' if i == 1 else f'{i}nd Year')
                        for i in range(1, 3)
                    ]
                else:
                    choices = []

                self.fields['educyr_level'].choices = choices

            except EducLevel.DoesNotExist:
                self.fields['educyr_level'].choices = []
        else:
            self.fields['educyr_level'].choices = []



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
            'course',
            'gwa',
            'y_e_t_graduate_col',
            # 'status',
        ]

