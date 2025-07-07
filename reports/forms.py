from django import forms
from home.models import *
from finance.models import *
from application.models import *
from grantees.models import *
from ph_geography.models import *

class ListOfGranteesFilterForm(forms.Form):
    start_date = forms.DateField(label='Start Date', widget=forms.DateInput(attrs={'class': 'form-control form-control-xs', 'type': 'date'}), required=False)
    end_date = forms.DateField(label='End Date', widget=forms.DateInput(attrs={'class': 'form-control form-control-xs', 'type': 'date'}), required=False)
    region = forms.ModelChoiceField(queryset=Region.objects.all(), label="Region", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    province = forms.ModelChoiceField(queryset=Province.objects.none(), label="Province", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    municipality = forms.ModelChoiceField(queryset=Municipality.objects.none(), label="Municipality", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    SEX_CHOICES = (
        ('', 'Choose from the list'),
        ('Male', 'Male'),
        ('Female', 'Female'),
    )
    sex = forms.ChoiceField(label='Sex', widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False, choices=SEX_CHOICES)

    grantee_status = forms.ModelChoiceField(queryset=GranteeStatus.objects.all(), label="Grantee Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    military_status = forms.ModelChoiceField(queryset=MilStatus.objects.all(), label="Military Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)


    REPORT_TEMPLATE_CHOICES = (
        ('Grantees by Military Status', 'Grantees by Military Status'),
        ('Grantees by Status', 'Grantees by Status'),
    )
    report_template = forms.ChoiceField(label='Report Template', widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True, choices=REPORT_TEMPLATE_CHOICES)

class ApplicationSummaryFilterForm(forms.Form):
    grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    program = forms.ModelChoiceField(queryset=Program.objects.all(), label="Program", widget=forms.Select( attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    school = forms.ModelChoiceField(queryset=SchoolList.objects.all(), label="School", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    date_applied = forms.DateField(label="Date Applied", widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm border border-radius-md',}), required=False)
    date_approved = forms.DateField(label="Date Approved",widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm border border-radius-md',}), required=False)
    educ_level = forms.ModelChoiceField(queryset=EducLevel.objects.all(), label="Educational Level", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    #educyr_level = forms.ChoiceField(choices=[], label="Year Level", widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    educyr_level = forms.ChoiceField(choices=[], label="Educational Year Level",widget=forms.Select(attrs={'class': 'form-control form-control-sm select2','id': 'id_educyr_level','style': 'width:100%;',}), required=False)
    course = forms.ChoiceField(choices=[], label="Course",widget=forms.Select(attrs={'class': 'form-control form-control-sm select2','id': 'id_course','style': 'width:100%;',}), required=False)
    status = forms.ModelChoiceField(queryset=AppStatus.objects.all(), label="Application Status", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    
    start_date = forms.DateField(label='Start Date (Date Appoved)', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date'}), required=False)
    end_date = forms.DateField(label='End Date (Date Appoved)', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date'}), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Populate distinct course values from Application model
        courses = Application.objects.values_list('course', flat=True).distinct().exclude(course__isnull=True).exclude(course__exact='').order_by('course')
        course_choices = [('', 'Choose from the list')] + [(c, c) for c in courses]
        self.fields['course'].choices = course_choices

        educ_level_id = self.data.get('educ_level')
        if educ_level_id:
            try:
                educ_level = EducLevel.objects.get(id=educ_level_id)
                name = educ_level.educ_level.lower().replace(" ", "")

                if 'elementary' in name:
                    choices = [(f'Grade {i}', f'Grade {i}') for i in range(1, 7)]
                elif 'highschool' in name:
                    choices = [(f'Grade {i}', f'Grade {i}') for i in range(7, 13)]
                elif 'college' in name:
                    choices = [(f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year' if i == 3 else f'{i}th Year',
                                f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year' if i == 3 else f'{i}th Year')
                            for i in range(1, 7)]
                elif 'graduate' in name:
                    choices = [(f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year',
                                f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year') for i in range(1, 4)]
                elif 'tech' in name or 'voc' in name:
                    choices = [(f'{i}st Year' if i == 1 else f'{i}nd Year',
                                f'{i}st Year' if i == 1 else f'{i}nd Year') for i in range(1, 3)]
                else:
                    choices = []

                self.fields['educyr_level'].choices = choices

            except EducLevel.DoesNotExist:
                self.fields['educyr_level'].choices = []

class PartnerSchoolsFilterForm(forms.Form):
    region = forms.ModelChoiceField(queryset=Region.objects.all(), label="Region", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    province = forms.ModelChoiceField(queryset=Province.objects.none(), label="Province", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    municipality = forms.ModelChoiceField(queryset=Municipality.objects.none(), label="Municipality", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    SCHOOL_CATEGORY = (
        ('', '-- S E L E C T --'),
        ('Public', 'Public'),
        ('Private', 'Private'),
    )
    school_category = forms.ChoiceField(choices = SCHOOL_CATEGORY, label="School Category", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)

class StipendSummaryFilterForm(forms.Form):
    stipend_status = forms.ModelChoiceField(queryset=PaymentStatus.objects.all(), label="Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    stipend_source = forms.ModelChoiceField(queryset=StipendSource.objects.all(), label="Stipend Source", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    start_date = forms.DateField(label='Start Date (OR Date)', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date'}), required=False)
    end_date = forms.DateField(label='End Date (OR Date)', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date'}), required=False)

    grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    program = forms.ModelChoiceField(queryset=Program.objects.all(), label="Program", widget=forms.Select( attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    school = forms.ModelChoiceField(queryset=SchoolList.objects.all(), label="School", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    educ_level = forms.ModelChoiceField(queryset=EducLevel.objects.all(), label="Educational Level", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    educyr_level = forms.ChoiceField(choices=[], label="Educational Year Level",widget=forms.Select(attrs={'class': 'form-control form-control-sm select2','id': 'id_educyr_level','style': 'width:100%;',}), required=False)

class TuitionSummaryFilterForm(forms.Form):
    tuition_status = forms.ModelChoiceField(queryset=PaymentStatus.objects.all(), label="Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    tuition_source = forms.ModelChoiceField(queryset=TuitionSource.objects.all(), label="Tuition Source", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    start_date = forms.DateField(label='Start Date (OR Date)', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date'}), required=False)
    end_date = forms.DateField(label='End Date (OR Date)', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date'}), required=False)
    
    grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    program = forms.ModelChoiceField(queryset=Program.objects.all(), label="Program", widget=forms.Select( attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    school = forms.ModelChoiceField(queryset=SchoolList.objects.all(), label="School", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    educ_level = forms.ModelChoiceField(queryset=EducLevel.objects.all(), label="Educational Level", widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;',}), required=False)
    educyr_level = forms.ChoiceField(choices=[], label="Educational Year Level",widget=forms.Select(attrs={'class': 'form-control form-control-sm select2','id': 'id_educyr_level','style': 'width:100%;',}), required=False)