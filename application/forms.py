from django import forms
from django.contrib.auth.models import User
from django.forms import Form, MultipleChoiceField, ChoiceField
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *
from django.core.validators import RegexValidator

from home.models import *
from grantees.models import *
from django.forms import inlineformset_factory


class ApplicationForm(forms.ModelForm):
  #required_css_class = 'required'
    profile = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee Name", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    program = forms.ModelChoiceField(queryset=Program.objects.all(), label="Program", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    app_school = forms.ModelChoiceField(queryset=SchoolList.objects.all(), label="School", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    date_applied = forms.DateField(label='Date Applied', required=True, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}),)
    date_approved = forms.DateField(label='Date Approved', required=False, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}),)
    schoolyr_applied = forms.CharField(label='School Year Applied', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    schoolyr_approved = forms.CharField(label='School Year Approved', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    educ_level = forms.ModelChoiceField(queryset=EducLevel.objects.all(), label="Educational Level", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    educyr_level = forms.CharField(label='Educational Year Level', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    course = forms.CharField(label='Course', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    gwa = forms.DecimalField(label='General Weighted Average', max_digits=4, decimal_places=2, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    y_e_t_graduate_col = forms.CharField(label='Expected Year to Graduate', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    status = forms.ModelChoiceField(queryset=AppStatus.objects.all(), label="Application Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
    class Meta:
        model = Application
        fields = ['profile', 'program', 'app_school', 'date_applied', 'date_approved', 'schoolyr_applied', 'schoolyr_approved', 'educ_level', 'educyr_level', 'course', 'gwa', 'y_e_t_graduate_col', 'status']



  
    def __init__(self, *args, **kwargs):
            self.request = kwargs.pop('request', None)  # Remove 'request' from kwargs
            super().__init__(*args, **kwargs)
            # You can now use self.request if needed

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

class ApplicationFilterForm(forms.Form):
    profile = forms.ModelChoiceField(
        queryset=GranteeProfile.objects.all(),
        label="Grantee",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_grantee'
        }),
        required=False
    )

    date_applied_from = forms.DateField(
        label="Date Applied (From)",
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date',
            'id': 'id_date_applied_from'
        }),
        required=False
    )

    date_applied_to = forms.DateField(
        label="To",
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date',
            'id': 'id_date_applied_to'
        }),
        required=False
    )

    date_approved_from = forms.DateField(
        label="Date Approved (From)",
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date',
            'id': 'id_date_approved_from'
        }),
        required=False
    )

    date_approved_to = forms.DateField(
        label="To",
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date',
            'id': 'id_date_approved_to'
        }),
        required=False
    )

    program = forms.ModelChoiceField(
        queryset=Program.objects.all(),
        label="Program",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_program'
        }),
        required=False
    )

    app_school = forms.ModelChoiceField(
        queryset=SchoolList.objects.all(),
        label="School",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_app_school'
        }),
        required=False
    )

    educ_level = forms.ModelChoiceField(
        queryset=EducLevel.objects.all(),
        label="Education Level",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_educ_level'
        }),
        required=False
    )

    status = forms.ModelChoiceField(
        queryset=AppStatus.objects.all(),
        label="Status",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_status'
        }),
        required=False
    )