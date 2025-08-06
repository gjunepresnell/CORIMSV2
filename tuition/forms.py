from django import forms
from django.contrib.auth.models import User
from bootstrap_modal_forms.forms import BSModalModelForm
from .models import *
from django.forms import ModelChoiceField

class EPATuitionForm(BSModalModelForm):
  application = forms.ModelChoiceField(queryset=Application.objects.all(), label="Application", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  batch_file = forms.ModelChoiceField(queryset=BatchFile.objects.all(), label="Batch File", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  mode_payment = forms.ModelChoiceField(queryset=Mode.objects.all(), label="Mode of Payment", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  tuition_source = forms.ModelChoiceField(queryset=TuitionSource.objects.all(), label="Tuition Source", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  date_processed = forms.DateField(label='Date Processed', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}), required=True)
  period_covered = forms.CharField(label='Period Covered', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  amount = forms.FloatField(label='Amount', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  amount_words = forms.CharField(label='Amount in Words', max_length=250, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  

  def __init__(self, *args, **kwargs):
    grantee_uuid = kwargs.pop('grantee_uuid', None)
    super().__init__(*args, **kwargs)

    # Filter to show only applications with status "Complete Requirements"
    self.fields['application'].queryset = Application.objects.filter(
        profile__unique_id=grantee_uuid,
        status_id=2 
    )

  class Meta:
    model = TuitionFee
    fields = ['application', 'batch_file', 'mode_payment', 'tuition_source', 'date_processed', 'period_covered', 'amount', 'amount_words',]

class TuitionUpdateForm(BSModalModelForm):
  debit1 = forms.ModelChoiceField(queryset=Cards.objects.all(), label="Debit Card 1", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  debit2 = forms.ModelChoiceField(queryset=Cards.objects.all(), label="Debit Card 2", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  credit1 = forms.ModelChoiceField(queryset=Cards.objects.all(), label="Credit Card 1", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  credit2 = forms.ModelChoiceField(queryset=Cards.objects.all(), label="Credit Card 2", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  ebso_acct = forms.ModelChoiceField(queryset=EBSOAcct.objects.all(), label="EBSO Acct #", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  payment_number = forms.CharField(label='Payment Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  addressee = forms.CharField(label='Addressee', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)  
  position = forms.CharField(label='Position', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  dems_number = forms.CharField(label='Dems Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  bank_name = forms.CharField(label='Bank Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  acct_number = forms.CharField(label='Account Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  or_number = forms.CharField(label='OR Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  or_date = forms.DateField(label='OR Date', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}), required=False)
  date_booker = forms.DateField(label='Date Booker', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}), required=False)
  payment_order = forms.CharField(label='Payment Order', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  date_accountant = forms.DateField(label='Date Accountant', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}), required=False)
  dv_number = forms.CharField(label='DV Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  check_number = forms.CharField(label='Check Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  opns_manager = forms.CharField(label='Opns Manager', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  accountant = forms.CharField(label='Accountant', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  chief = forms.CharField(label='Chief', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  remarks = forms.CharField(label='Remarks', widget=forms.Textarea(attrs={'class': 'form-control form-control-sm border border-radius-', 'rows': 4,}), required=False)
  payment_status = forms.ModelChoiceField(queryset=PaymentStatus.objects.all(), label="Payment Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  
  class Meta:
    model = TuitionFee
    fields = ['payment_status', 'debit1', 'debit2', 'credit1', 'credit2', 'ebso_acct', 'payment_number', 'addressee', 'position', 'dems_number', 'bank_name', 'acct_number', 'or_number', 'or_date', 'date_booker', 'payment_order', 'date_accountant', 'dv_number', 'check_number', 'opns_manager', 'accountant', 'chief', 'remarks', ]
    
class TuitionStatusForm(BSModalModelForm):
  payment_status = forms.ModelChoiceField(queryset=PaymentStatus.objects.all(), label="Payment Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  
  class Meta:
    model = TuitionFee
    fields = ['payment_status', ]


class CustomApplicationModelChoiceField(ModelChoiceField):
  def label_from_instance(self, obj):
    return f"{obj.profile} ({obj.program} | {obj.schoolyr_approved} | {obj.course} | {obj.educ_level} | {obj.educyr_level})"
  
class CreateTuitionForm(BSModalModelForm):
  application = CustomApplicationModelChoiceField(queryset=Application.objects.all(), label="Application", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  batch_file = forms.ModelChoiceField(queryset=BatchFile.objects.all(), label="Batch File", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  mode_payment = forms.ModelChoiceField(queryset=Mode.objects.all(), label="Mode of Payment", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  tuition_source = forms.ModelChoiceField(queryset=TuitionSource.objects.all(), label="Tuition Source", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=True)
  date_processed = forms.DateField(label='Date Processed', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}), required=True)
  period_covered = forms.CharField(label='Period Covered', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  amount = forms.FloatField(label='Amount', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  amount_words = forms.CharField(label='Amount in Words', max_length=250, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=True)
  
  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.fields['application'].queryset = Application.objects.filter(status__app_status="Complete Requirements").order_by('profile_id', '-date_approved').distinct('profile_id')
  

  class Meta:
    model = TuitionFee
    fields = ['application', 'batch_file', 'mode_payment', 'tuition_source', 'date_processed', 'period_covered', 'amount', 'amount_words',]

class TuitionFilterForm(forms.Form):
  grantee = forms.ModelChoiceField(queryset=GranteeProfile.objects.all(), label="Grantee", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  mode_payment = forms.ModelChoiceField(queryset=Mode.objects.all(), label="Mode of Payment", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  tuition_source = forms.ModelChoiceField(queryset=TuitionSource.objects.all(), label="Tuition Source", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  payment_status = forms.ModelChoiceField(queryset=PaymentStatus.objects.all(), label="Payment Status", widget=forms.Select(attrs={'class':'form-control form-control-sm border border-radius-md select2', 'style': 'width:100%;', }), required=False)
  date_processed = forms.DateField(label='Date Processed', widget=forms.DateInput(attrs={'class': 'form-control form-control-sm border border-radius', 'type': 'date'}), required=False)
  period_covered = forms.CharField(label='Period Covered', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
  amount = forms.FloatField(label='Amount', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius-',}), required=False)
