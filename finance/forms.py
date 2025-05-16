from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm, SetPasswordForm, PasswordResetForm, UsernameField
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *

class TuitionSourceModelForm(BSModalModelForm):
  tuition_name = forms.CharField(label='Tuition Name', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = TuitionSource
    fields = ['tuition_name' , 'is_active']

class StipendSourceModelForm(BSModalModelForm):
  stipend_name = forms.CharField(label='Stipend Name', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = StipendSource
    fields = ['stipend_name' , 'is_active']

class CardsModelForm(BSModalModelForm):
  card_name = forms.CharField(label='Card Name', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  code = forms.CharField(label='Code', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  type = forms.CharField(label='Type', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = Cards
    fields = ['card_name' ,'code' ,'type' , 'is_active']


class BatchFileModelForm(BSModalModelForm):
  batch_file = forms.CharField(label='Batch File', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = BatchFile
    fields = ['batch_file' , 'is_active']


class ModeModelForm(BSModalModelForm):
  mode = forms.CharField(label='Mode of Payment', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = Mode
    fields = ['mode' , 'is_active']


class PaymentStatusModelForm(BSModalModelForm):
  status = forms.CharField(label='Payment Status', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = PaymentStatus
    fields = ['status' , 'is_active']


class EBSOAcctModelForm(BSModalModelForm):
  account = forms.CharField(label='EBSO Account', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=True)
  is_active = forms.BooleanField(required=False, initial=True, label='Active Status')
  
  class Meta:
    model = EBSOAcct
    fields = ['account' , 'is_active']