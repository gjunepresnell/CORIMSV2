from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

class CommonInfo(models.Model):
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )
  
  class Meta:
    abstract = True

class TuitionSource(CommonInfo):

  tuition_name = models.CharField(verbose_name='Tuition Name', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_tuition_source', )
  
  def __str__(self):
    return self.tuition_name
  
  class Meta:
    verbose_name = "Tuition Source"
    verbose_name_plural = "Tuition Sources"
    ordering = ('created_at', )


#stipend source model
class StipendSource(CommonInfo):

  stipend_name = models.CharField(verbose_name='Stipend Name', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_stipend_source', )
  
  def __str__(self):
    return self.stipend_name
  
  class Meta:
    verbose_name = "Stipend Source"
    verbose_name_plural = "Stipend Sources"
    ordering = ('created_at', )

#cards
class Cards(CommonInfo):

  card_name = models.CharField(verbose_name='Card Name', max_length=255, null=False, blank=False, )
  code = models.CharField(verbose_name='Code', max_length=255, null=False, blank=False, )
  type = models.CharField(verbose_name='Type', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_card', )
  
  def __str__(self):
    return self.card_name
  
  class Meta:
    verbose_name = "Cards"
    verbose_name_plural = "Cards"
    ordering = ('created_at', )


    #BatchFile
class BatchFile(CommonInfo):

  batch_file = models.CharField(verbose_name='Card Name', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_batchfile', )
  
  def __str__(self):
    return self.batch_file
  
  class Meta:
    verbose_name = "Batch File"
    verbose_name_plural = "Batch Files"
    ordering = ('created_at', )


    #mode of payment
class Mode(CommonInfo):

  mode = models.CharField(verbose_name='Mode of Payment', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_mode_of_payment', )
  
  def __str__(self):
    return self.mode
  
  class Meta:
    verbose_name = "Mode of Payment"
    verbose_name_plural = "Mode of Payments"
    ordering = ('created_at', )


    #Payment Status
class PaymentStatus(CommonInfo):

  status = models.CharField(verbose_name='Payment Status', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_payment_status', )
  
  def __str__(self):
    return self.status
  
  class Meta:
    verbose_name = "Payment Status"
    verbose_name_plural = "Payments Status"
    ordering = ('created_at', )



    #EBSOAcct
class EBSOAcct(CommonInfo):

  account = models.CharField(verbose_name='EBSO Account', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active', default=True)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_EBSOAcct', )
  
  def __str__(self):
    return self.account
  
  class Meta:
    verbose_name = "EBSO Account"
    verbose_name_plural = "EBSO Accounts"
    ordering = ('created_at', )