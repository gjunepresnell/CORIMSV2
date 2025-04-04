from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm, SetPasswordForm, PasswordResetForm, UsernameField
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *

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

class LoginForm(AuthenticationForm):
  username = UsernameField(widget=forms.TextInput(attrs={
      'class': 'form-control',
  }))
  password = forms.CharField(max_length=50, widget=forms.PasswordInput(attrs={
      'class': 'form-control'
  }))
    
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

class ProgramModelForm(BSModalModelForm):
  
  program_name = forms.CharField(label='Program', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  program_description = forms.CharField(label='Description', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = Program
    fields = ['program_name', 'program_description']

class MilStatusModelForm(BSModalModelForm):
  mil_status = forms.CharField(label='Military Status', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = MilStatus
    fields = ['mil_status']

class AFPCAAClassificationModelForm(BSModalModelForm):
  afpcaa_classification = forms.CharField(label='AFPCAA Classification', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = AFPCAAClassification
    fields = ['afpcaa_classification']

class EducLevelModelForm(BSModalModelForm):
  educ_level = forms.CharField(label='Educational Level', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = EducLevel
    fields = ['educ_level']

class AppStatusModelForm(BSModalModelForm):
  app_status = forms.CharField(label='Application Status', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = AppStatus
    fields = ['app_status']

class GranteeStatusModelForm(BSModalModelForm):
  grantee_status = forms.CharField(label='Grantee Status', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = GranteeStatus
    fields = ['grantee_status']

class TSStatusModelForm(BSModalModelForm):
  ts_status = forms.CharField(label='Tuition/Stipend Status', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  class Meta:
    model = TSStatus
    fields = ['ts_status']