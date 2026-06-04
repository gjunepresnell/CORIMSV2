from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm, SetPasswordForm, PasswordResetForm, UsernameField
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from captcha.fields import CaptchaField

class RegistrationForm(UserCreationForm):
  password1 = forms.CharField(
      label=_("Password"),
      widget=forms.PasswordInput(attrs={'class': 'form-control'}),
  )
  password2 = forms.CharField(
      label=_("Password Confirmation"),
      widget=forms.PasswordInput(attrs={'class': 'form-control'}),
  )

  class Meta:
    model = User
    fields = ('username', 'email', )

    widgets = {
      'username': forms.TextInput(attrs={
          'class': 'form-control'
      }),
      'email': forms.EmailInput(attrs={
          'class': 'form-control'
      })
    }


class OptionForm(forms.ModelForm):
  app_name = forms.CharField(label='Application Name', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  app_brand = forms.CharField(label='Application Brand', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  app_description = forms.CharField(label='Application Description', widget=forms.Textarea(attrs={'class': 'form-control form-control-sm', 'rows': 3}), required=True)
  app_logo = forms.ImageField(allow_empty_file=True, widget=forms.FileInput(attrs={'class': 'custom-file-input'}), required=False)
  THEME_CHOICES = (
    ('dark', 'Dark'),
    ('light', 'Light'),
  )
  theme = forms.ChoiceField(label='Theme', widget=forms.RadioSelect(attrs={'class': 'd-flex justify-content-between w-50',}), required=True, choices=THEME_CHOICES)
  theme_color = forms.CharField(label='Theme Color', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm', 'readonly': True}), required=True)
  upload_max_size = forms.IntegerField(label='Upload Max Size', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)

  class Meta:
    model = Option
    fields = ['app_name', 'app_brand', 'app_description', 'app_logo', 'theme', 'theme_color', 'upload_max_size']

    
class LoginForm(AuthenticationForm):
  username = UsernameField(widget=forms.TextInput(attrs={
      'class': 'form-control',
  }))
  password = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
      'class': 'form-control'
    
  }))
  captcha = CaptchaField()
    
  def clean_username(self):
    username = self.cleaned_data['username']
    return username
  
  def clean_password(self):
    password = self.cleaned_data['password']
    return password

class UserPasswordResetForm(PasswordResetForm):
  email = forms.EmailField(widget=forms.EmailInput(attrs={
    'class': 'form-control',
    'placeholder': 'Email'
  }))

class UserSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'New Password'
    }), label="New Password")
    new_password2 = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Confirm New Password'
    }), label="Confirm New Password")

class UserPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Old Password'
    }), label='Old Password')
    new_password1 = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'New Password'
    }), label="New Password")
    new_password2 = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Confirm New Password'
    }), label="Confirm New Password")

class RankModelForm(BSModalModelForm):
  TYPE_CHOICES = (
    ('', '-- S E L E C T --'),
    ('Officer', 'Officer'),
    ('EP', 'EP'),
    ('CHR', 'CHR'),
  )
  rank = forms.CharField(label='Rank', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  rank_full = forms.CharField(label='Rank Name', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  grade = forms.IntegerField(label='Grade', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  type = forms.ChoiceField(choices = TYPE_CHOICES, label="Type", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  
  class Meta:
    model = Rank
    fields = ['rank', 'rank_full', 'grade', 'type']

class OfficeModelForm(BSModalModelForm):
  PROGRAM_CHOICES = (
    ('', '-- S E L E C T --'),
    (1,1),
    (2,2),
    (3,3),
    (4,4),
  )
  office = forms.CharField(label='Office', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  office_name = forms.CharField(label='Office Name', max_length=500, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  office_category = forms.ModelChoiceField(queryset=OfficeCategory.objects.all(), label="Office Category", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  program = forms.ChoiceField(choices = PROGRAM_CHOICES, label="Program", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  class Meta:
    model = Office
    fields = ['office', 'office_name', 'office_category', 'program']

class BOSModelForm(BSModalModelForm):
  MS_CHOICES = (
    ('', '-- S E L E C T --'),
    ('PA', 'PA'),
    ('PN', 'PN'),
    ('PAF', 'PAF'),
    ('TAS', 'TAS'),
    ('CHR', 'CHR'),
  )
  bos = forms.CharField(label='Branch of Service', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  ms = forms.ChoiceField(choices = MS_CHOICES, label="Major Service", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  class Meta:
    model = BOS
    fields = ['bos', 'ms']

class RoleModelForm(BSModalModelForm):
  role = forms.CharField(label='User Role', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)

  class Meta:
    model = Role
    fields = ['role']


class CreateProfileForm(forms.ModelForm):
  middle_name = forms.CharField(label='Middle Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  ext_name = forms.CharField(label='Extension Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  afpsn = forms.CharField(label='AFPSN', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  rank = forms.ModelChoiceField(queryset=Rank.objects.filter(type='Officer'), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="BOS", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  office = forms.ModelChoiceField(queryset=Office.objects.all(), label="Office", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  
  class Meta:
    model = Profile
    fields = ['middle_name', 'ext_name', 'rank', 'bos', 'office', ]

class UpdateMyProfileForm(forms.ModelForm):
  required_css_class = 'required'
  rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="BOS", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  middle_name = forms.CharField(label='Middle Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  ext_name = forms.CharField(label='Extension Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=False)
  picture = forms.ImageField(label='Picture', allow_empty_file=True, widget=forms.FileInput(attrs={}), required=False)
  office = forms.ModelChoiceField(queryset=Office.objects.all(), label="Office", widget=forms.Select(attrs={'class':'form-control form-control-sm select2', 'style': 'width:100%;', }), required=False)
  
  
  class Meta:
    model = Profile
    fields = ['rank', 'bos', 'middle_name', 'ext_name', 'picture', 'office']
  
class UpdateMyUserForm(UserChangeForm):
  required_css_class = 'required'
  username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm', 'readonly': True,}), required=False)
  email = forms.EmailField(label='Email', max_length=254, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm', 'readonly': True,}), required=False)
  first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',}), required=True)
  
  class Meta:
    model = User
    fields = ['username', 'email', 'first_name', 'last_name']


class ProfileUserChangePassForm(BSModalModelForm, UserCreationForm):
    required_css_class = 'required'
    

    class Meta:
        model = User
        fields = ['password1', 'password2']

# User Management
class CreateUserForm2(UserCreationForm):
  username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  email = forms.EmailField(label='Email', max_length=254, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  password1 = forms.CharField(label='Password', max_length=128, widget=forms.PasswordInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  password2 = forms.CharField(label='Confirm Password', max_length=128, widget=forms.PasswordInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  is_active = forms.BooleanField(label='Is active?', widget=forms.CheckboxInput(attrs={'class': 'form-check-input ms-auto',}), required=False)
  first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  
  def clean_username(self):
    username = self.cleaned_data['username']
    return username
  
  def clean_password(self):
    password1 = self.cleaned_data['password']
    return password1
  
  class Meta:
    model = User
    fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2', 'is_active', ]

class UpdateUserForm(UserChangeForm):
  username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'readonly': True,}), required=True)
  email = forms.EmailField(label='Email', max_length=254, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'readonly': True,}), required=True)
  is_active = forms.BooleanField(label='Is active?', widget=forms.CheckboxInput(attrs={'class': 'form-check-input ms-auto',}), required=False)
  first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  
  class Meta:
    model = User
    fields = ['username', 'email', 'first_name', 'last_name', 'is_active', ]

class ProfileForm(forms.ModelForm):
  middle_name = forms.CharField(label='Middle Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  ext_name = forms.CharField(label='Extension Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  afpsn = forms.CharField(label='AFPSN', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="Branch of Service", widget=forms.Select(attrs={'class':'form-control form-control-lg select2', 'style': 'width:100%;', }), required=True)
  office = forms.ModelChoiceField(queryset=Office.objects.all(), label="Office", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  role = forms.ModelChoiceField(queryset=Role.objects.all(), label="Role", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  
  class Meta:
    model = Profile
    fields = ['middle_name', 'ext_name', 'afpsn', 'rank', 'bos', 'picture', 'office', 'role', ]

class DeductionTypeForm(forms.ModelForm):
  deduction_type = forms.CharField(label='Deduction Type', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)

  class Meta:
    model = DeductionType
    fields = ['deduction_type', ]

class EmployeeModelForm(BSModalModelForm):
  employee_id = forms.CharField(label='Employee ID', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  first_name = forms.CharField(label='First Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  last_name = forms.CharField(label='Last Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  middle_name = forms.CharField(label='Middle Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  ext_name = forms.CharField(label='Extension Name', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="Branch of Service", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  office = forms.ModelChoiceField(queryset=Office.objects.all(), label="Office", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)

  class Meta:
    model = Employee
    fields = ['employee_id', 'first_name', 'last_name', 'middle_name', 'ext_name', 'rank', 'bos', 'office', ]
              
class DeductionModelForm(BSModalModelForm):
  employee = forms.ModelChoiceField(queryset=Employee.objects.all(), label="Employee", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  deduction_type = forms.ModelChoiceField(queryset=DeductionType.objects.all(), label="Deduction Type", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  amount = forms.DecimalField(label='Amount', max_digits=10, decimal_places=2, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  receipt_number = forms.CharField(label='Receipt Number', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)
  date = forms.DateField(label='Date', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius-md', 'type': 'date',}), required=True)
  month = forms.ChoiceField(choices=[(i, i) for i in range(1, 13)], label="Month", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  year = forms.ChoiceField(choices=[(i, i) for i in range(1990, 2031)], label="Year", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True) 

  class Meta:
    model = Deduction
    fields = ['employee', 'deduction_type', 'amount', 'receipt_number', 'date', 'month', 'year']

class SignatoryModelForm(BSModalModelForm):
  signatory_name = (
    ('', '-- S E L E C T --'),
    ('Prepared by', 'Prepared by'),
    ('Certified by', 'Certified by'),
    ('Approved by', 'Approved by'),
  )

  name = forms.CharField(label='Name', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  position = forms.CharField(label='Position', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=True)
  rank = forms.ModelChoiceField(queryset=Rank.objects.all(), label="Rank", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  bos = forms.ModelChoiceField(queryset=BOS.objects.all(), label="Branch of Service", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  afpos = forms.CharField(label='AFPOS', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-md',}), required=False)

  signatory_name = forms.ChoiceField(label='Signatory Name', choices=signatory_name, widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  
  is_active = forms.BooleanField(label='is Active', widget=forms.CheckboxInput(attrs={'class': ' ms-auto',}), required=True, initial=True)
  class Meta:
    model = Signatory
    fields = ['name', 'position', 'rank', 'afpos', 'bos', 'signatory_name', 'is_active']