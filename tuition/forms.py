from django import forms
from django.utils.translation import gettext_lazy as _
from .models import *
from .models import TuitionFee  
from grantees.models import GranteeProfile  


class TuitionFeeForm(forms.ModelForm):

    application = forms.ModelChoiceField(queryset=Application.objects.all(),label="Application",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    batch_file = forms.ModelChoiceField(queryset=BatchFile.objects.all(),label="Batch File",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    mode = forms.ModelChoiceField(queryset=Mode.objects.all(),label="Mode of Payment",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    status = forms.ModelChoiceField(queryset=PaymentStatus.objects.all(),label="Payment Status",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    debit1 = forms.ModelChoiceField(queryset=Cards.objects.all(),label="Debit 1",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    debit2 = forms.ModelChoiceField(queryset=Cards.objects.all(),label="Debit 2",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    credit1 = forms.ModelChoiceField(queryset=Cards.objects.all(),label="Credit 1",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    credit2 = forms.ModelChoiceField(queryset=Cards.objects.all(),label="Credit 2",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    account = forms.ModelChoiceField(queryset=EBSOAcct.objects.all(),label="EBSO Account",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;',}),required=False)
    tuition_source = forms.ModelChoiceField(queryset=TuitionSource.objects.all(),label="Tuition Source",widget=forms.Select(attrs={'class': 'form-control form-control-sm border border-radius-md select2','style': 'width:100%;'}),required=False)
    date_processed = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}))
    payment_number = forms.CharField(label='Payment Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    period_covered = forms.CharField(label='Period Covered', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    actual_tuition = forms.FloatField(label='Actual Tuition', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    amount = forms.FloatField(label='Amount', widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    amount_words = forms.CharField(label='Amount in Words', max_length=255, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    addressee = forms.CharField(label='Addressee', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    position = forms.CharField(label='Position', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    dems_number = forms.CharField(label='DEMS Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    bank_name = forms.CharField(label='Bank Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    acct_number = forms.CharField(label='Account Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    or_number = forms.CharField(label='OR Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    or_date = forms.DateField(label='OR Date',widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}))
    remarks = forms.CharField(label='Remarks', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    date_booker = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}))
    payment_order = forms.CharField(label='Payment Order', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    date_accountant = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}))
    dv_number = forms.CharField(label='DV Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    check_number = forms.CharField(label='Check Number', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    opns_manager = forms.CharField(label='Operations Manager', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    accountant = forms.CharField(label='Accountant', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)
    chief = forms.CharField(label='Chief', max_length=30, widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border border-radius',}), required=False)

    def __init__(self, *args, **kwargs):
            self.request = kwargs.pop('request', None)
            super().__init__(*args, **kwargs)
    class Meta:
        model = TuitionFee
        fields = '__all__'
        widgets = {
            field.name: forms.TextInput(attrs={'class': 'form-control form-control-sm'})
            for field in TuitionFee._meta.fields
            if isinstance(field, (models.CharField, models.FloatField))
            and field.name not in ['or_date', 'date_processed', 'date_booker', 'date_accountant']
        }







class TuitionFilterForm(forms.Form):
    profile = forms.ModelChoiceField(
        queryset=GranteeProfile.objects.all(),
        label="Grantee",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_grantee'
        }),
        required=False
    )

    application = forms.ModelChoiceField(
        queryset=Application.objects.all(),
        label="Application",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_application'
        }),
        required=False
    )

    tuition_souce = forms.ModelChoiceField(
        queryset=TuitionSource.objects.all(),
        label="Tuition Source",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_tuition_souce'
        }),
        required=False
    )

    status = forms.ModelChoiceField(
        queryset=PaymentStatus.objects.all(),
        label="Payment Status",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_status'
        }),
        required=False
    )

    date_processed = forms.DateField(
        label="Date Processed",
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date',
            'id': 'id_date_processed'
        }),
        required=False
    )

    payment_number = forms.ModelChoiceField(
        queryset=TuitionFee.objects.values_list('payment_number', flat=True).distinct(),
        label="Payment Number",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_payment_number'
        }),
        required=False
    )

    account = forms.ModelChoiceField(
        queryset=EBSOAcct.objects.all(),
        label="EBSO Account",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm select2',
            'id': 'id_account'
        }),
        required=False
    )

    