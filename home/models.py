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
  sy_month = (
    ('January', 'January'),
    ('February', 'February'),
    ('March', 'March'),
    ('April', 'April'),
    ('May', 'May'),
    ('June', 'June'),
    ('July', 'July'),
    ('August', 'August'),
    ('September', 'September'),
    ('October', 'October'),
    ('November', 'November'),
    ('December', 'December'),
  )
  app_name = models.CharField('Application Name', max_length=255, default='App Name', null=False, blank=False, )
  app_brand = models.CharField('Application Brand', max_length=100, default='App Brand', null=False, blank=False, )
  app_description = models.TextField('Application Description', default=None, null=True, blank=True, )
  app_logo = models.ImageField('Application Logo', default='logo/default-logo.png', upload_to='logo', null=True, blank=True, )
  theme = models.CharField('Theme', max_length=100, default='dark', null=False, blank=False, )
  theme_color = models.CharField('Theme Color', max_length=100, default='navy', null=False, blank=False, )
  upload_max_size = models.IntegerField('Upload Max Size', default=0, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_option', )
  start_month = models.CharField(verbose_name='Start Month', null=True, blank=True, choices=sy_month, )
  end_month = models.CharField(verbose_name='End Month', null=True, blank=True, choices=sy_month, )
  
  def __str__(self):
    return self.app_brand
  
  class Meta:
    verbose_name = "Option"
    verbose_name_plural = "Options"
    ordering = ('created_at', )

class Program(CommonInfo):

  program_name = models.CharField(verbose_name='Program', max_length=100, null=False, blank=False, )
  program_description = models.CharField(verbose_name='Description', max_length=255, null=False, blank=False, )  
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_program', )
  
  def __str__(self):
    return self.program_name
  
  class Meta:
    verbose_name = "Program"
    verbose_name_plural = "Programs"
    ordering = ('created_at', )


class MilStatus(CommonInfo):

  mil_status = models.CharField(verbose_name='Military Status', max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_mil_status', )
  
  def __str__(self):
    return self.mil_status
  
  class Meta:
    verbose_name = "MilStatus"
    verbose_name_plural = "MilStatus"
    ordering = ('created_at', )

class AFPCAAClassification(CommonInfo):

  afpcaa_classification = models.CharField(verbose_name='AFPCAA Classification', max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_afpcaa_classification', )
  
  def __str__(self):
    return self.afpcaa_classification
  
  class Meta:
    verbose_name = "AFPCAA Classification"
    verbose_name_plural = "AFPCAA Classifications"
    ordering = ('created_at', )

class EducLevel(CommonInfo):

  educ_level = models.CharField(verbose_name='Educational Level', max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_educ_level', )
  
  def __str__(self):
    return self.educ_level
  
  class Meta:
    verbose_name = "Educational Level"
    verbose_name_plural = "Educational Levels"
    ordering = ('created_at', )

class AppStatus(CommonInfo):

  app_status = models.CharField(verbose_name='Application Status', max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_app_status', )
  
  def __str__(self):
    return self.app_status
  
  class Meta:
    verbose_name = "Application Status"
    verbose_name_plural = "Application Status"
    ordering = ('created_at', )

class GranteeStatus(CommonInfo):

  grantee_status = models.CharField(verbose_name='Grantee Status', max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_grantee_status', )
  
  def __str__(self):
    return self.grantee_status
  
  class Meta:
    verbose_name = "Grantee Status"
    verbose_name_plural = "Grantee Status"
    ordering = ('created_at', )

class TSStatus(CommonInfo):

  ts_status = models.CharField(verbose_name='Grantee Status', max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_ts_status', )
  
  def __str__(self):
    return self.ts_status
  
  class Meta:
    verbose_name = "Tuition/Stipend Status"
    verbose_name_plural = "Tuition/Stipend Status"
    ordering = ('created_at', )


class SchoolList(CommonInfo):
  SCHOOL_CATERGORY = (
      ('Public', 'Public'),
      ('Private', 'Private'),
    )
  school_list = models.CharField(verbose_name='School List', max_length=100, null=False, blank=False, )
  school_address = models.CharField(verbose_name='School Address', max_length=100, null=False, blank=False, )
  school_category = models.CharField('School Category', max_length=255, null=False, blank=False, choices=SCHOOL_CATERGORY, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_school_list', )

  def __str__(self):
    return self.school_list

  class Meta:
    verbose_name = "School List"
    verbose_name_plural = "School List"
    ordering = ('created_at', )


class EducGradeLevel(CommonInfo):
    educ_level = models.ForeignKey(EducLevel, verbose_name='Educational Level', default=None, null=True, blank=True, related_name='educ_grade_level', on_delete=models.RESTRICT, )
    educ_grade_level = models.CharField(verbose_name='Educational Grade Level', max_length=50, null=False, blank=False, )
    semester = models.CharField(verbose_name='Semester', max_length=50, null=True, blank=True, )
    updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_educ_grade_level', )
    
    def __str__(self):
        return self.educ_grade_level
    
    class Meta:
      verbose_name = "Educational Grade Level"
      verbose_name_plural = "Educational Grade Levels"
      ordering = ('created_at', )
      unique_together = ('educ_level', 'educ_grade_level', 'semester', )