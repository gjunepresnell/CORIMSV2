from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from application.models import Application
from finance.models import *
from tuition.models import *
from django.utils.translation import gettext_lazy as _
import uuid

class CommonInfo(models.Model):
    unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
    created_at = models.DateTimeField('Created At', auto_now_add=True)
    updated_at = models.DateTimeField('Updated At', auto_now=True)

    class Meta:
        abstract = True

class TuitionFee(CommonInfo):
    application = models.ForeignKey(Application, verbose_name='Application', on_delete=models.CASCADE, related_name='tuition_application')
    batch_file = models.ForeignKey(BatchFile, verbose_name='Batch File', on_delete=models.CASCADE, related_name='tuition_batch_file')

    #mode_payment = models.ForeignKey(ModePayment, verbose_name='Mode of Payment', on_delete=models.CASCADE, related_name='tuition_mode_payment')
    #payment_status = models.ForeignKey(PaymentStatus, verbose_name='Payment Status', on_delete=models.CASCADE, related_name='tuition_payment_status')

    debit1 = models.ForeignKey(Cards, verbose_name='Debit 1', on_delete=models.CASCADE, related_name='tuition_debit1')
    debit2 = models.ForeignKey(Cards, verbose_name='Debit 2', on_delete=models.CASCADE, related_name='tuition_debit2')
    credit1 = models.ForeignKey(Cards, verbose_name='Credit 1', on_delete=models.CASCADE, related_name='tuition_credit1')
    credit2 = models.ForeignKey(Cards, verbose_name='Credit 2', on_delete=models.CASCADE, related_name='tuition_credit2')

    #ebso_acct = models.ForeignKey(EbsoAcct, verbose_name='EBSO Account', on_delete=models.CASCADE, related_name='ebso_acct')

    tuition_source = models.ForeignKey(TuitionSource, verbose_name='Tuition Source', on_delete=models.CASCADE, related_name='tuition_tuition_source')
    date_processed = models.DateTimeField(verbose_name='Date Processed')
    payment_number = models.CharField(verbose_name='Payment Number', max_length=30)
    period_covered = models.CharField(verbose_name='Period Covered', max_length=30)
    actual_tuition = models.FloatField(verbose_name='Actual Tuition')
    amount = models.FloatField(verbose_name='Amount')
    amount_words = models.CharField(verbose_name='Amount in Words', max_length=255)
    addressee = models.CharField(verbose_name='Addressee', max_length=30)
    position = models.CharField(verbose_name='Position', max_length=30)
    dems_number = models.CharField(verbose_name='DEMS Number', max_length=30)
    bank_name = models.CharField(verbose_name='Bank Name', max_length=100)
    acct_number = models.CharField(verbose_name='Account Number', max_length=30)
    or_number = models.CharField(verbose_name='OR Number', max_length=30)
    or_date = models.DateTimeField(verbose_name='OR Date')
    remarks = models.CharField(verbose_name='Remarks', max_length=100)
    date_booker = models.DateTimeField(verbose_name='Date Booked')
    payment_order = models.CharField(verbose_name='Payment Order', max_length=30)
    date_accountant = models.DateTimeField(verbose_name='Date Accountant')
    dv_number = models.CharField(verbose_name='DV Number', max_length=30)
    check_number = models.CharField(verbose_name='Check Number', max_length=30)
    opns_manager = models.CharField(verbose_name='Operations Manager', max_length=30)
    accountant = models.CharField(verbose_name='Accountant', max_length=30)
    chief = models.CharField(verbose_name='Chief', max_length=30)
    is_active = models.BooleanField(verbose_name='Is Active', default=True)

    updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Tuition Fee - {self.payment_number}"

    class Meta:
        verbose_name = "Tuition Fee"
        verbose_name_plural = "Tuition Fee"
        ordering = ('created_at',)