from django import forms
from home.models import *
from grantees.models import *
from ph_geography.models import *

class ListOfGranteesFilterForm(forms.Form):
    start_date = forms.DateField(label='Start Date', widget=forms.DateInput(attrs={'class': 'form-control form-control-xs', 'type': 'date'}), required=True)
    end_date = forms.DateField(label='End Date', widget=forms.DateInput(attrs={'class': 'form-control form-control-xs', 'type': 'date'}), required=True)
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