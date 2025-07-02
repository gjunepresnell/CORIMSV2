from django.db import models
from django.contrib.auth.models import User
from home.models import *
from home.functions import *
from application.models import *
from finance.models import *
import uuid
class CommonInfo(models.Model):
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )
  
  class Meta:
    abstract = True


class TuitionFee(CommonInfo):
  uuid = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  application = models.ForeignKey(Application, verbose_name='Application', null=False, blank=False, on_delete=models.CASCADE, related_name='tuition_application', )
  batch_file = models.ForeignKey(BatchFile, verbose_name='Batch File', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_batch_file', )
  mode_payment = models.ForeignKey(Mode, verbose_name='Mode of Payment', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_mode_payment', )
  payment_status = models.ForeignKey(PaymentStatus, verbose_name='Payment Status', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_payment_status', )
  debit1 = models.ForeignKey(Cards, verbose_name='Debit Card 1', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_debit1', )
  debit2 = models.ForeignKey(Cards, verbose_name='Debit Card 2', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_debit2', )
  credit1 = models.ForeignKey(Cards, verbose_name='Credit Card 1', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_credit1', )
  credit2 = models.ForeignKey(Cards, verbose_name='Credit Card 2', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_credit2', )
  ebso_acct = models.ForeignKey(EBSOAcct, verbose_name='EBSO Acct #', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_ebsoacct1', )
  tuition_source = models.ForeignKey(TuitionSource, verbose_name='Tuition Source', null=True, blank=True, default=None, on_delete=models.RESTRICT, related_name='tuition_tuitionsource', )
  date_processed = models.DateField(verbose_name='Date Processed', null=True, blank=True, default=None, )
  payment_number = models.CharField('Payment Number', max_length=30, null=True, blank=True, default=None, )
  period_covered = models.CharField('Period Covered', max_length=30, null=True, blank=True, default=None, )
  actual_tuition = models.DecimalField('Actual Tuition', max_length=30, null=False, blank=False, default=0.00, decimal_places=2, max_digits=15, )
  amount = models.DecimalField('Amount', max_length=30, null=False, blank=False, default=0.00, decimal_places=2, max_digits=15, )
  amount_words = models.CharField('Amount in Words', max_length=250, null=True, blank=True, default=None, )
  addressee = models.CharField('Addressee', max_length=30, null=True, blank=True, default=None, )
  position = models.CharField('Position', max_length=30, null=True, blank=True, default=None, )
  dems_number = models.CharField('Dems Number', max_length=30, null=True, blank=True, default=None, )
  bank_name = models.CharField('Bank Name', max_length=100, null=True, blank=True, default=None, )
  acct_number = models.CharField('Account Number', max_length=30, null=True, blank=True, default=None, )
  or_number = models.CharField('OR Number', max_length=30, null=True, blank=True, default=None, )
  or_date = models.DateField(verbose_name='OR Date', null=True, blank=True, default=None, )
  remarks = models.TextField('Remarks', null=True, blank=True, default=None, )
  date_booker = models.DateField(verbose_name='Date Booker', null=True, blank=True, default=None, )
  payment_order = models.CharField('Payment Order', max_length=30, null=True, blank=True, default=None, )
  date_accountant = models.DateField(verbose_name='Date Accountant', null=True, blank=True, default=None, )
  dv_number = models.CharField('DV Number', max_length=30, null=True, blank=True, default=None, )
  check_number = models.CharField('Check Number', max_length=30, null=True, blank=True, default=None, )
  opns_manager = models.CharField('Opns Manager', max_length=30, null=True, blank=True, default=None, )
  accountant = models.CharField('Accountant', max_length=30, null=True, blank=True, default=None, )
  chief = models.CharField('Chief', max_length=30, null=True, blank=True, default=None, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True, )
  
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_tuition', )
  
  def __str__(self):
    return f'{self.mode_payment} - {self.payment_status} ({format_currency(self.amount)})'
  
  def get_color_status(self):
    if self.payment_status.status == 'Paid':
      return 'success'
    elif self.payment_status.status == 'Pending':
      return 'warning'
    else:
      return 'info'
  
  class Meta:
    verbose_name = "Tuition"
    verbose_name_plural = "Tuitions"
    ordering = ('created_at', )