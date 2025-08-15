from django import forms
from django.contrib.auth.models import User
from django.forms import Form, MultipleChoiceField, ChoiceField
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *
from django.core.validators import RegexValidator
from django.forms import inlineformset_factory
from django.core.validators import RegexValidator
from home.models import *
from ph_geography.models import * # type: ignore


class CreateAFPCAAForm(forms.ModelForm):
  numeric_validator = RegexValidator(regex=r'^\d+$', message='Only numbers are allowed.')
  required_css_class = 'required'
  afpcaa_first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  afpcaa_last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  afpcaa_middle_name = forms.CharField(label='Middle Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  afpcaa_ext_name = forms.CharField(label='Extension Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  afpcaa_rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  afpcaa_bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="BOS", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)  
  afpsn = forms.CharField(label='AFPSN', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  afpcaa_mil_status = forms.ModelChoiceField(queryset=MilStatus.objects.all(), label="Military Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  afpcaa_office = forms.ModelChoiceField(queryset=Office.objects.all(), label="Office", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  afpcaa_classification = forms.ModelChoiceField(queryset=AFPCAAClassification.objects.all(), label="Classification", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  afpcaa_phone_number = forms.CharField(label='Phone Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  afpcaa_cp_number = forms.CharField(label='Mobile Number', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  afpcaa_email = forms.CharField(label='Email', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  afpcaa_dod = forms.DateField(label='Date of Death', required=False, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}),)
  afpcaa_dob = forms.DateField(label='Date of Birth', required=True, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}),)
  afpcaa_pob = forms.CharField(label='Place of Birth', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  afpcaa_phone_number = forms.CharField(
    label='Phone Number',
    max_length=11,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=False
  )

  afpcaa_cp_number = forms.CharField(
    label='Mobile Number',
    max_length=11,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=False
  )

  CIVIL_STATUS_CHOICES = (
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Widowed', 'Widowed'),
    ('Separated', 'Separated'),
  )
  afpcaa_civil_status = forms.ChoiceField(label='Civil Status', widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius', 'style': 'width:100%;', }), required=True, choices=CIVIL_STATUS_CHOICES)
  SEX_CHOICES = (
    ('Male', 'Male'),
    ('Female', 'Female'),
  )
  afpcaa_sex = forms.ChoiceField(label='Sex', widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius', 'style': 'width:100%;', }), required=True, choices=SEX_CHOICES)
  is_solo = forms.BooleanField(label="Is Solo Parent?", widget=forms.CheckboxInput(attrs={'class':'custom-control-input'}), required=False)

  class Meta:
    model = AFPCAA
    fields = ['afpcaa_first_name', 'afpcaa_last_name','afpcaa_middle_name', 'afpcaa_ext_name', 'afpcaa_rank', 'afpcaa_bos', 'afpsn', 'afpcaa_mil_status', 'afpcaa_classification', 'afpcaa_phone_number', 'afpcaa_cp_number', 'afpcaa_pob', 'afpcaa_dob', 'afpcaa_dod', 'afpcaa_civil_status', 'afpcaa_sex', 'is_solo', 'afpcaa_email', 'afpcaa_office', 'afpcaa_office']

  def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)  # Remove 'request' from kwargs
        super().__init__(*args, **kwargs)
        # You can now use self.request if needed




class CreateGuardianForm(forms.ModelForm):
  numeric_validator = RegexValidator(regex=r'^\d+$', message='Only numbers are allowed.')
  required_css_class = 'required'
  guardian_first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  guardian_last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  guardian_middle_name = forms.CharField(label='Middle Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  guardian_ext_name = forms.CharField(label='Extension Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  guardian_mailing_address = forms.CharField(label='Complete Address', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  guardian_provincial_address  = forms.CharField(label='Provincial Address', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  guardian_email = forms.CharField(label='Email', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  
  guardian_phone_number = forms.CharField(
    label='Phone Number',
    max_length=11,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=False
  )

  guardian_cp_number = forms.CharField(
    label='Mobile Number',
    max_length=11,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=False
  )


  def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)  # Safely remove 'request'
        super().__init__(*args, **kwargs)
  
  class Meta:
    model = Guardian
    fields = ['guardian_first_name', 'guardian_last_name', 'guardian_middle_name', 'guardian_ext_name', 'guardian_mailing_address','guardian_provincial_address', 'guardian_email', 'guardian_phone_number', 'guardian_cp_number' ]






class GranteeProfileForm(forms.ModelForm):
  numeric_validator = RegexValidator(regex=r'^\d+$', message='Only numbers are allowed.')
  firstname = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  middle_name = forms.CharField(label='Middle Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  lastname = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  ext_name = forms.CharField(label='Extension Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="Branch of Service", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  # grantee_afpcaa = forms.ModelChoiceField(queryset=AFPCAA.objects.all(), label="AFPCAA", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  # grantee_guardian = forms.ModelChoiceField(queryset=Guardian.objects.all(), label="Guardian", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  afpcaa_relationship = forms.CharField(label='AFPCAA Relationship', max_length=50, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  grantee_email = forms.CharField(label='Email', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  
  dob = forms.DateField(label='Date of Birth', required=True, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}),)
  pob = forms.CharField(label='Place of Birth', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  religion = forms.CharField(label='Religion', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  CIVIL_STATUS_CHOICES = (
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Widowed', 'Widowed'),
    ('Separated', 'Separated'),
  )
  civil_status = forms.ChoiceField(label='Civil Status', widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True, choices=CIVIL_STATUS_CHOICES)
  
  SEX_CHOICES = (
    ('Male', 'Male'),
    ('Female', 'Female'),
  )
  sex = forms.ChoiceField(label='Sex', widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True, choices=SEX_CHOICES)
  
  # grantee_status = forms.ModelChoiceField(queryset=GranteeStatus.objects.all(), label="Grantee Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  
  region = forms.ModelChoiceField(queryset=Region.objects.all(), label="Region", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  province = forms.ModelChoiceField(queryset=Province.objects.none(), label="Province", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  municipality = forms.ModelChoiceField(queryset=Municipality.objects.none(), label="Municipality", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  barangay = forms.ModelChoiceField(queryset=Barangay.objects.none(), label="Barangay", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  street = forms.CharField(label='Street', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  house_number = forms.CharField(label='House Number', max_length=6, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  mailing_address = forms.CharField(label='Mailing Address', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  provincial_address = forms.CharField(label='Provincial Address', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  
  phone_number = forms.CharField(
    label='Phone Number',
    max_length=11,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=False
  )
  
  cp_number = forms.CharField(
    label='Mobile Number',
    max_length=11,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=True
  )

  zip_code = forms.CharField(
    label='Zip Code',
    max_length=6,
    validators=[numeric_validator],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-sm border border-radius',
        'inputmode': 'numeric',
        'pattern': r'\d*'
    }),
    required=False
  )

  picture = forms.ImageField(label='Picture', allow_empty_file=True, widget=forms.FileInput(attrs={}), required=False)
  office = forms.ModelChoiceField(queryset=Office.objects.all(), label="Office", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  

  def __init__(self, *args, **kwargs):
    self.request = kwargs.pop('request', None)
    super().__init__(*args, **kwargs)

    # Always default to empty
    self.fields['province'].queryset = Province.objects.none()
    self.fields['municipality'].queryset = Municipality.objects.none()
    self.fields['barangay'].queryset = Barangay.objects.none()

    if self.data:
        # Populate from POST data
        try:
            region_id = int(self.data.get('region'))
            self.fields['province'].queryset = Province.objects.filter(region_id=region_id)
        except (ValueError, TypeError):
            pass

        try:
            province_id = int(self.data.get('province'))
            self.fields['municipality'].queryset = Municipality.objects.filter(province_id=province_id)
        except (ValueError, TypeError):
            pass

        try:
            municipality_id = int(self.data.get('municipality'))
            self.fields['barangay'].queryset = Barangay.objects.filter(municipality_id=municipality_id)
        except (ValueError, TypeError):
            pass

    elif self.instance and self.instance.pk:
        # Populate from instance (for edit forms)
        if self.instance.region:
            self.fields['province'].queryset = Province.objects.filter(region_id=self.instance.region.id)
        if self.instance.province:
            self.fields['municipality'].queryset = Municipality.objects.filter(province_id=self.instance.province.id)
        if self.instance.municipality:
            self.fields['barangay'].queryset = Barangay.objects.filter(municipality_id=self.instance.municipality.id)



  class Meta:
    model = GranteeProfile
    fields = ['firstname', 'middle_name', 'lastname', 'ext_name', 'rank', 'bos', 'afpcaa_relationship', 'religion', 'dob', 'pob', 'civil_status', 'sex', 'grantee_status', 'region', 'province', 'municipality', 'barangay', 'house_number', 'street',  'zip_code', 'mailing_address', 'provincial_address', 'phone_number', 'office' , 'cp_number' , 'picture', 'grantee_email']


class GranteeListForm(forms.Form):
  grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee Name Filter", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:60%;', }), required=True)
  grantee_status = forms.ModelChoiceField(queryset=GranteeStatus.objects.all(), label="Grantee Status Filter", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:60%;', }), required=False)
  afpcaa = forms.ModelChoiceField(queryset=AFPCAA.objects, label='AFP/CAA', widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:60%;', }), required=False)

  
class AFPCAAListForm(forms.Form):
  
  afpcaa = forms.ModelChoiceField(queryset=AFPCAA.objects, label='AFPCAA', widget=forms.Select(attrs={'class':'form-control form-control-xs select2', 'style': 'width:100%;', }), required=False)
  afpcaa_mil_status = forms.ModelChoiceField(queryset=MilStatus.objects.all(), label="AFPCAA Military Status Filter", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)

class GuardianListForm(forms.Form):
  
  guardian = forms.ModelChoiceField(queryset=Guardian.objects, label='Guardian', widget=forms.Select(attrs={'class':'form-control form-control-xs select2', 'style': 'width:100%;', }), required=False)

class DependentForm(forms.ModelForm):
  full_name = forms.CharField(label='Full Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  dob = forms.DateField(label='Date of Birth', required=True, widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}),)
  year_level = forms.CharField(label='Year Level', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
  educ_program = forms.ModelChoiceField(queryset=Program.objects.all(), label="Educational Program", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  
  class Meta:
      model = Dependent
      fields = ['full_name', 'dob', 'year_level', 'educ_program']

class GranteeExcelUploadForm(forms.Form):
    excel_file = forms.FileField(label="Upload Excel File")