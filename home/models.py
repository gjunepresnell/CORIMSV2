# # -*- encoding: utf-8 -*-
# """
# Copyright (c) 2019 - present AppSeed.us
# """

from django.db import models

from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
import uuid

class CommonInfo(models.Model):
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )
  
  class Meta:
    abstract = True

class Rank(CommonInfo):
  TYPE_CHOICES = (
    ('Officer', 'Officer'),
    ('EP', 'EP'),
    ('CHR', 'CHR'),
  )
  rank = models.CharField('Rank', max_length=100, null=False, blank=False, )
  rank_full = models.CharField('Rank Name', max_length=255, null=True, blank=True, )  
  grade = models.IntegerField('Grade', null=False, blank=False, )
  type = models.CharField('Type', max_length=255, null=False, blank=False, choices=TYPE_CHOICES, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_rank', )
  
  def __str__(self):
    return self.rank
  
  class Meta:
    verbose_name = "Rank"
    verbose_name_plural = "Ranks"
    ordering = ('created_at', )
    unique_together = ('rank', 'type', )

class BOS(CommonInfo):
  MS_CHOICES = (
    ('PA', 'PA'),
    ('PN', 'PN'),
    ('PAF', 'PAF'),
    ('TAS', 'TAS'),
    ('CHR', 'CHR'),
  )
  bos = models.CharField('Branch of Service', max_length=100, null=False, blank=False, )
  ms = models.CharField('Major Service', max_length=100, choices=MS_CHOICES, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_bos', )
  
  def __str__(self):
    return self.bos
  
  class Meta:
    verbose_name = "BOS"
    verbose_name_plural = "BOS"
    ordering = ('created_at', )
    unique_together = ('bos', 'ms', )

class OfficeCategory(CommonInfo):
  CATEGORY_CHOICES = (
    ('Command', 'Command'),
    ('Personal Staff', 'Personal Staff'),
    ('Special Staff', 'Special Staff'),
    ('Coordinating Staff', 'Coordinating Staff'),
    ('AFPWSSUs', 'AFPWSSUs'),
    ('UCs', 'UCs'),
    ('MS', 'MS'),
  )
  category = models.CharField('Office Category', max_length=255, null=False, blank=False, choices=CATEGORY_CHOICES, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_officecategory', )
  
  def __str__(self):
    return self.category
  
  class Meta:
    verbose_name = "Office Category"
    verbose_name_plural = "Office Categories"
    ordering = ('created_at', )

class Office(CommonInfo):
  PROGRAM_CHOICES = (
    (1,1),
    (2,2),
    (3,3),
    (4,4),
  )
  office = models.CharField(verbose_name='Office', max_length=255, null=False, blank=False, )
  office_name = models.CharField(verbose_name='Office Name', max_length=500, null=True, blank=True, )
  office_category = models.ForeignKey(OfficeCategory, verbose_name='Office Category', null=False, blank=False, related_name='office_category', on_delete=models.RESTRICT, default=1)
  program = models.IntegerField(verbose_name='Program', null=False, blank=False, choices=PROGRAM_CHOICES, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_office', )
  
  def __str__(self):
    return self.office
  
  class Meta:
    verbose_name = "Office"
    verbose_name_plural = "Offices"
    ordering = ('created_at', )

class Role(CommonInfo):
  role = models.CharField('Role', unique=True, max_length=255, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_role', )
  
  def __str__(self):
    return self.role
  
  class Meta:
    verbose_name = "Role"
    verbose_name_plural = "Roles"
    ordering = ('created_at', )

def get_default_role():
    return Role.objects.filter(role="Applicant").values_list("id", flat=True).first()

class Profile(CommonInfo):
  user = models.OneToOneField(User, on_delete=models.CASCADE)  
  uuid = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  middle_name = models.CharField('Middle Name', max_length=100, default=None, null=True, blank=True, )
  ext_name = models.CharField('Extension Name', max_length=100, default=None, null=True, blank=True, )
  afpsn = models.CharField('AFPSN', max_length=20, default=None, null=True, blank=True, )
  rank = models.ForeignKey(Rank, verbose_name='Rank', default=None, null=True, blank=True, related_name='profile_rank', on_delete=models.RESTRICT, )
  bos = models.ForeignKey(BOS, verbose_name='BOS', default=None, null=True, blank=True, related_name='profile_bos', on_delete=models.RESTRICT, )
  office = models.ForeignKey(Office, verbose_name='Office', default=None, null=True, blank=True, related_name='profile_office', on_delete=models.RESTRICT, )
  role = models.ForeignKey(Role, verbose_name='Role', default=get_default_role, null=True, blank=True, related_name='profile_role', on_delete=models.RESTRICT, )
  picture = models.ImageField('Picture', default='default-profile-user.png', upload_to='profile_pics', null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_profile', )

  def __str__(self):
    str = ""
    if self.rank:
      str += self.rank.rank + " "
    if self.user.first_name:
      str += self.user.first_name + " "
    if self.user.last_name:
      str += self.user.last_name + " "
    if self.bos:
      str += self.bos.bos + " "
    if self.rank and self.rank.type == "Officer":
      str = str.upper()
    return f"{str.strip()}"

  class Meta:
    verbose_name        = "Profile"
    verbose_name_plural = "Profiles"
    ordering = ('created_at', )

class Option(CommonInfo):

  app_name = models.CharField('Application Name', max_length=255, default='App Name', null=False, blank=False, )
  app_brand = models.CharField('Application Brand', max_length=100, default='App Brand', null=False, blank=False, )
  app_description = models.TextField('Application Description', default=None, null=True, blank=True, )
  app_logo = models.ImageField('Application Logo', default='logo/default-logo.png', upload_to='logo', null=True, blank=True, )
  theme = models.CharField('Theme', max_length=100, default='dark', null=False, blank=False, )
  theme_color = models.CharField('Theme Color', max_length=100, default='navy', null=False, blank=False, )
  upload_max_size = models.IntegerField('Upload Max Size', default=0, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_option', )
  
  def __str__(self):
    return self.app_brand
  
  class Meta:
    verbose_name = "Option"
    verbose_name_plural = "Options"
    ordering = ('created_at', )

class DeductionType(CommonInfo):
  deduction_type = models.CharField('Deduction Type', max_length=255, unique=True, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_deductiontype', )
  
  def __str__(self):
    return self.deduction_type
  
  class Meta:
    verbose_name = "Deduction Type"
    verbose_name_plural = "Deduction Types"
    ordering = ('created_at', )

class Employee(CommonInfo):
  employee_id = models.CharField('Employee ID', max_length=20, unique=True, null=False, blank=False, )
  first_name = models.CharField('First Name', max_length=100, null=False, blank=False, )
  last_name = models.CharField('Last Name', max_length=100, null=False, blank=False, )
  middle_name = models.CharField('Middle Name', max_length=100, null=True, blank=True, )
  ext_name = models.CharField('Extension Name', max_length=100, null=True, blank=True, )
  rank = models.ForeignKey(Rank, verbose_name='Rank', default=None, null=True, blank=True, related_name='employee_rank', on_delete=models.RESTRICT, )
  bos = models.ForeignKey(BOS, verbose_name='BOS', default=None, null=True, blank=True, related_name='employee_bos', on_delete=models.RESTRICT, )
  office = models.ForeignKey(Office, verbose_name='Office', default=None, null=True, blank=True, related_name='employee_office', on_delete=models.RESTRICT, ) 
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_employee', )
  
  def __str__(self):
    return self.employee_id
  
  class Meta:
    verbose_name = "Employee"
    verbose_name_plural = "Employees"
    ordering = ('created_at', )

class Deduction(CommonInfo):
  employee = models.ForeignKey(Employee, verbose_name='Employee', null=False, blank=False, related_name='deduction_employee', on_delete=models.CASCADE, )
  deduction_type = models.ForeignKey(DeductionType, verbose_name='Deduction Type', null=False, blank=False, related_name='deduction_deductiontype', on_delete=models.RESTRICT, )
  amount = models.DecimalField('Amount', max_digits=12, decimal_places=2, null=False, blank=False, )
  receipt_number = models.CharField('Receipt Number', max_length=255, null=True, blank=True, )
  date = models.DateField('Date', null=False, blank=False,)
  month = models.CharField(verbose_name='Month', null=True, blank=True,)
  year = models.CharField(verbose_name='Year', null=True, blank=True,)
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_deduction', )
  

  def __str__(self):
    return f"{self.employee.employee_id} - {self.deduction_type.deduction_type}"
  
  class Meta:
    verbose_name = "Deduction"
    verbose_name_plural = "Deductions"
    ordering = ('created_at', )

class Signatory(CommonInfo):
  signatory_name = (
    ('Prepared by', 'Prepared by'),
    ('Certified by', 'Certified Correct by'),
    ('Approved by', 'Approved by'),
    )

  name = models.CharField('Name', max_length=255, null=False, blank=False, )
  position = models.CharField('Position', max_length=255, null=False, blank=False, )
  is_active = models.BooleanField('Is Active', default=True, null=False, blank=False, )
  signatory_name = models.CharField('Signatory Name', max_length=255, null=False, blank=False, choices=signatory_name, )  
  rank = models.ForeignKey(Rank, verbose_name='Rank', default=None, null=True, blank=True, related_name='signatory_rank', on_delete=models.RESTRICT, )
  bos = models.ForeignKey(BOS, verbose_name='BOS', default=None, null=True, blank=True, related_name='signatory_bos', on_delete=models.RESTRICT, )
  afpos = models.CharField('AFPOS', max_length=255, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_signatory', )

  def __str__(self):
    return self.name
  
  class Meta:
    verbose_name = "Signatory"
    verbose_name_plural = "Signatories"
    ordering = ('created_at', )