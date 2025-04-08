from django import forms
from django.contrib.auth.models import User
from django.forms import Form, MultipleChoiceField, ChoiceField
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *

from home.models import *
from phil_loc.models import *
# from phil_loc.models import PhAddress

class CreateAFPCAAForm(forms.ModelForm):
  #required_css_class = 'required'
  afpcaa_first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  afpcaa_last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  afpcaa_middle_name = forms.CharField(label='Middle Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  afpcaa_ext_name = forms.CharField(label='Extension Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  afpcaa_rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  afpcaa_bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="BOS", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)  
  afpsn = forms.CharField(label='AFPSN', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  afpcaa_mil_status = forms.ModelChoiceField(queryset=MilStatus.objects.all(), label="Military Status", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  afpcaa_classification = forms.ModelChoiceField(queryset=AFPCAAClassification.objects.all(), label="Classification", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  afpcaa_phone_number = forms.CharField(label='Phone Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  afpcaa_cp_number = forms.CharField(label='Mobile Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  afpcaa_dod = forms.DateField(label='Date of Death', required=False, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm', 'type': 'date'}),)
  afpcaa_dob = forms.DateField(label='Date of Birth', required=True, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm', 'type': 'date'}),)
  afpcaa_pob = forms.CharField(label='Place of Birth', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  CIVIL_STATUS_CHOICES = (
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Widowed', 'Widowed'),
    ('Separated', 'Separated'),
  )
  afpcaa_civil_status = forms.ChoiceField(label='Civil Status', widget=forms.Select(attrs={'class':'form-control form-control-lg select2', 'style': 'width:100%;', }), required=True, choices=CIVIL_STATUS_CHOICES)
  SEX_CHOICES = (
    ('Male', 'Male'),
    ('Female', 'Female'),
  )
  afpcaa_sex = forms.ChoiceField(label='Sex', widget=forms.Select(attrs={'class':'form-control form-control-lg select2', 'style': 'width:100%;', }), required=True, choices=SEX_CHOICES)


  class Meta:
    model = AFPCAA
    fields = ['afpcaa_first_name', 'afpcaa_last_name','afpcaa_middle_name', 'afpcaa_ext_name', 'afpcaa_rank', 'afpcaa_bos', 'afpsn', 'afpcaa_mil_status', 'afpcaa_classification', 'afpcaa_phone_number', 'afpcaa_cp_number', 'afpcaa_pob', 'afpcaa_dob', 'afpcaa_dod', 'afpcaa_civil_status' ]

  def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)  # Remove 'request' from kwargs
        super().__init__(*args, **kwargs)
        # You can now use self.request if needed


class CreateGuardianForm(forms.ModelForm):
  required_css_class = 'required'
  guardian_first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  guardian_last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  

  
  class Meta:
    model = Guardian
    fields = ['guardian_first_name', 'guardian_last_name', ]

class GranteeProfileForm(forms.ModelForm):
  firstname = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  middle_name = forms.CharField(label='Middle Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  lastname = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  ext_name = forms.CharField(label='Extension Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="Branch of Service", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  afpcaa = forms.ModelChoiceField(queryset=AFPCAA.objects.all(), label="AFPCAA", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  guardian = forms.ModelChoiceField(queryset=Guardian.objects.all(), label="Guardian", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  afpcaa_relationship = forms.CharField(label='AFPCAA Relationship', max_length=50, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  complete_address = forms.CharField(label='Complete Address', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  cp_number = forms.CharField(label='Mobile Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  dob = forms.DateField(label='Date of Birth', required=True, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm', 'type': 'date'}),)
  pob = forms.CharField(label='Place of Birth', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  religion = forms.CharField(label='Religion', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  CIVIL_STATUS_CHOICES = (
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Widowed', 'Widowed'),
    ('Separated', 'Separated'),
  )
  civil_status = forms.ChoiceField(label='Civil Status', widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True, choices=CIVIL_STATUS_CHOICES)
  SEX_CHOICES = (
    ('Male', 'Male'),
    ('Female', 'Female'),
  )
  sex = forms.ChoiceField(label='Sex', widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True, choices=SEX_CHOICES)
  
  region = forms.ModelChoiceField(queryset=Region.objects.all(), label="Region", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  province = forms.ModelChoiceField(queryset=Province.objects.all(), label="Province", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  municipality = forms.ModelChoiceField(queryset=Municipality.objects.all(), label="Municipality", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  barangay = forms.ModelChoiceField(queryset=Barangay.objects.all(), label="Barangay", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=True)
  
  street = forms.CharField(label='Street', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  house_number = forms.CharField(label='House Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  zip_code = forms.CharField(label='Zip Code', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  mailing_address = forms.CharField(label='Mailing Address', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  provincial_address = forms.CharField(label='Provincial Address', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  phone_number = forms.CharField(label='Phone Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)

  

  class Meta:
      model = GranteeProfile
      fields = '__all__'
  
  
  
  
  # def __init__(self, *args, **kwargs):
  #         self.request = kwargs.pop('request', None)  # Remove 'request' from kwargs
  #         super().__init__(*args, **kwargs)

  def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)  # Remove 'request' from kwargs
        super().__init__(*args, **kwargs)
        if 'region' in self.data:
            try:
                region_id = int(self.data.get('region'))
                self.fields['province'].queryset = Province.objects.filter(reg_code=region_id)
            except (ValueError, TypeError):
                pass

        if 'province' in self.data:
            try:
                province_id = int(self.data.get('province'))
                self.fields['municipality'].queryset = Municipality.objects.filter(prov_code=province_id)
            except (ValueError, TypeError):
                pass

        if 'municipality' in self.data:
            try:
                municipality_id = int(self.data.get('municipality'))
                self.fields['barangay'].queryset = Barangay.objects.filter(city_mun_code=municipality_id)
            except (ValueError, TypeError):
                pass



  class Meta:
    model = GranteeProfile
    fields = ['firstname', 'middle_name', 'lastname', 'ext_name', 'rank', 'bos', 'afpcaa', 'guardian', 'afpcaa_relationship', 'complete_address', 'cp_number', 'dob', 'pob', 'religion', 'civil_status', 'sex', 'region', 'province', 'municipality', 'barangay', 'street', 'house_number', 'zip_code', 'mailing_address', 'provincial_address', 'phone_number', ]

class GranteeListForm(forms.Form):
  
  grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects, label='Grantee', widget=forms.Select(attrs={'class':'form-control form-control-xs select2', 'style': 'width:100%;', }), required=False)
  #afpcaa = forms.ModelChoiceField(queryset=AFPCAA.objects, label='Grantee', widget=forms.Select(attrs={'class':'form-control form-control-xs select2', 'style': 'width:100%;', }), required=False)


class AFPCAAListForm(forms.Form):
  
  afpcaa = forms.ModelChoiceField(queryset=AFPCAA.objects, label='AFPCAA', widget=forms.Select(attrs={'class':'form-control form-control-xs select2', 'style': 'width:100%;', }), required=False)


class GuardianListForm(forms.Form):
  
  guardian = forms.ModelChoiceField(queryset=Guardian.objects, label='Guardian', widget=forms.Select(attrs={'class':'form-control form-control-xs select2', 'style': 'width:100%;', }), required=False)