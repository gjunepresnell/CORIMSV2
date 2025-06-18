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
    batch_file = models.ForeignKey(BatchFile, verbose_name='Batch File',null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_batch_file')
    mode = models.ForeignKey(Mode, verbose_name='Mode of Payment',null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_mode_payment')
    status = models.ForeignKey(PaymentStatus, verbose_name='Payment Status',null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_payment_status')
    debit1 = models.ForeignKey(Cards, verbose_name='Debit 1', null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_debit1')
    debit2 = models.ForeignKey(Cards, verbose_name='Debit 2', null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_debit2')
    credit1 = models.ForeignKey(Cards, verbose_name='Credit 1', null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_credit1')
    credit2 = models.ForeignKey(Cards, verbose_name='Credit 2', null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_credit2')
    account = models.ForeignKey(EBSOAcct, verbose_name='EBSO Account', null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='ebso_acct')
    tuition_source = models.ForeignKey(TuitionSource, verbose_name='Tuition Source', null=True, blank=True, default=None, on_delete=models.CASCADE, related_name='tuition_tuition_source')
    date_processed = models.DateField(verbose_name='Date Processed', null=True, blank=True, default=None,)
    payment_number = models.CharField(verbose_name='Payment Number', null=True, blank=True, default=None, max_length=30)
    period_covered = models.CharField(verbose_name='Period Covered', null=True, blank=True, default=None, max_length=30)
    actual_tuition = models.FloatField(verbose_name='Actual Tuition', null=True, blank=True, default=None,)
    amount = models.FloatField(verbose_name='Amount', null=True, blank=True, default=None,)
    amount_words = models.CharField(verbose_name='Amount in Words', null=True, blank=True, default=None, max_length=255)
    addressee = models.CharField(verbose_name='Addressee', null=True, blank=True, default=None, max_length=30)
    position = models.CharField(verbose_name='Position', null=True, blank=True, default=None, max_length=30)
    dems_number = models.CharField(verbose_name='DEMS Number', null=True, blank=True, default=None, max_length=30)
    bank_name = models.CharField(verbose_name='Bank Name', null=True, blank=True, default=None, max_length=100)
    acct_number = models.CharField(verbose_name='Account Number', null=True, blank=True, default=None, max_length=30)
    or_number = models.CharField(verbose_name='OR Number', null=True, blank=True, default=None, max_length=30)
    or_date = models.DateField(verbose_name='OR Date', null=True, blank=True, default=None,)
    remarks = models.CharField(verbose_name='Remarks', null=True, blank=True, default=None, max_length=100)
    date_booker = models.DateField(verbose_name='Date Booked', null=True, blank=True, default=None,)
    payment_order = models.CharField(verbose_name='Payment Order', null=True, blank=True, default=None, max_length=30)
    date_accountant = models.DateField(verbose_name='Date Accountant', null=True, blank=True, default=None,)
    dv_number = models.CharField(verbose_name='DV Number', null=True, blank=True, default=None, max_length=30)
    check_number = models.CharField(verbose_name='Check Number', null=True, blank=True, default=None, max_length=30)
    opns_manager = models.CharField(verbose_name='Operations Manager', null=True, blank=True, default=None, max_length=30)
    accountant = models.CharField(verbose_name='Accountant', null=True, blank=True, default=None, max_length=30)
    chief = models.CharField(verbose_name='Chief', null=True, blank=True, default=None, max_length=30)
    is_active = models.BooleanField(verbose_name='Is Active', null=True, blank=True, default=None, )

    updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Tuition Fee - {self.payment_number}"

    class Meta:
        verbose_name = "Tuition Fee"
        verbose_name_plural = "Tuition Fee"
        ordering = ('created_at',)