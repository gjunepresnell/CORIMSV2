from django.db import models
from home.models import *
from grantees.models import *
from django.contrib.auth.models import User
import uuid

from ph_geography.models import Region, Province, Municipality, Barangay # type: ignore

class CommonInfo(models.Model):
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )

  class Meta:
    abstract = True

class GranteeProfile(CommonInfo):
  unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  office = models.ForeignKey(Office, verbose_name='Office', default=None, null=True, blank=True, related_name='granteeprofile_office', on_delete=models.RESTRICT, )
  rank = models.ForeignKey(Rank, verbose_name='Rank', default=None, null=True, blank=True, related_name='granteeprofile_rank', on_delete=models.RESTRICT, )
  bos = models.ForeignKey(BOS, verbose_name='BOS', default=None, null=True, blank=True, related_name='granteeprofile_bos', on_delete=models.RESTRICT, )
  grantee_afpcaa = models.ForeignKey('grantees.AFPCAA', verbose_name='AFP/CAA Member', default=None, null=True, blank=True, related_name='granteeprofile_afpcaa', on_delete=models.CASCADE, )
  grantee_guardian = models.ForeignKey('grantees.Guardian', verbose_name='Guardian', default=None, null=True, blank=True, related_name='granteeprofile_guardian', on_delete=models.CASCADE, )
  firstname = models.CharField('First Name', max_length=150, default=None, null=True, blank=True, )
  lastname = models.CharField('First Name', max_length=150, default=None, null=True, blank=True, )
  middle_name = models.CharField('Middle Name', max_length=100, default=None, null=True, blank=True, )
  ext_name = models.CharField('Extension Name', max_length=100, default=None, null=True, blank=True, )
  picture = models.ImageField('Picture', default='default-profile-user.png', upload_to='grantee_pics', null=True, blank=True, )
  afpcaa_relationship = models.CharField(verbose_name='Relationship', max_length=20, default=None, null=True, blank=True, )  
  grantee_email = models.EmailField(verbose_name='Email Address', max_length=254, default=None, null=True, blank=True, )
  cp_number = models.CharField(verbose_name='Cellphone Number', max_length=20, default=None, null=True, blank=True, )
  dob = models.DateField(verbose_name='Date of Birth', default=None, null=True, blank=True, )
  pob = models.CharField(verbose_name='Place of Birth', max_length=255, default=None, null=True, blank=True, )
  religion = models.CharField(verbose_name='Religion', max_length=255, default=None, null=True, blank=True, )
  CIVIL_STATUS_CHOICES = (
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Widowed', 'Widowed'),
    ('Separated', 'Separated'),
  )
  civil_status = models.CharField(verbose_name='Civil Status', max_length=100, choices=CIVIL_STATUS_CHOICES, default=None, null=True, blank=True, )
  SEX_CHOICES = (
    ('Male', 'Male'),
    ('Female', 'Female'),
  )
  sex = models.CharField(verbose_name='Sex', max_length=10, choices=SEX_CHOICES, default=None, null=True, blank=True, )  
  region = models.ForeignKey(Region, null=False, default=1, on_delete=models.CASCADE)
  province = models.ForeignKey(Province, null=False, default=1, on_delete=models.CASCADE)
  municipality = models.ForeignKey(Municipality, null=False, default=1, on_delete=models.CASCADE)
  barangay = models.ForeignKey(Barangay, null=False, default=1, on_delete=models.CASCADE)
  street = models.CharField(verbose_name='Street', max_length=100, default=None, null=True, blank=True, )
  house_number = models.CharField(verbose_name='House Number', max_length=20, default=None, null=True, blank=True, )
  zip_code = models.CharField(verbose_name='ZIP Code', max_length=20, default=None, null=True, blank=True, )
  mailing_address = models.CharField(verbose_name='Mailing Address', max_length=100, default=None, null=True, blank=True, )
  provincial_address = models.CharField(verbose_name='Provincial Address', max_length=100, default=None, null=True, blank=True, )
  phone_number = models.CharField(verbose_name='Phone Number', max_length=20, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='granteeprofile_updatedby', )
  grantee_status = models.ForeignKey(GranteeStatus, verbose_name='Grantee Status', default='3', null=True, blank=True, related_name='profile_grantee_status', on_delete=models.RESTRICT, )

  def __str__(self):
    full_name = ""  # Renamed variable to avoid conflicts with the built-in `str`
    
    # if self.rank:
    #     full_name += self.rank.rank + " "
    if self.firstname:
        full_name += self.firstname + " "
    if self.middle_name:
        initials = ''.join(name[0].upper() for name in self.middle_name.split())
        full_name += initials + " "
    if self.lastname:
        full_name += self.lastname + " "
    if self.ext_name:
        full_name += self.ext_name + " "
    # if self.bos:
    #     full_name += self.bos.bos + " "
    # if self.rank and self.rank.type == "Officer":
    #     full_name = full_name.upper()
    
    return full_name.strip()  # Removed unnecessary f-string
  
 
  @property
  def fullname(self):
      return str(self)
  
  def user_level(self):
    if self.user.is_superuser:
      return "Superuser"
    else:
      return self.user.groups.all()[0]
  
  class Meta:
    verbose_name = "GranteeProfile"
    verbose_name_plural = "GranteeProfiles"
    ordering = ('created_at', )
    unique_together = ('firstname', 'lastname', 'middle_name', )

class GranteeStatusLogs(CommonInfo):
  grantee = models.ForeignKey(GranteeProfile, null=False, default=1, on_delete=models.CASCADE)
  grantee_status = models.ForeignKey(GranteeStatus, null=False, default=1, on_delete=models.CASCADE)
  remarks = models.CharField(verbose_name='Remarks', max_length=255, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_classification', )
  
  def __str__(self):
    return f"{self.grantee_status}"

  class Meta:
    verbose_name = "Grantee Status Log"
    verbose_name_plural = "Grantee Status Logs"
    ordering = ('created_at', )

class AFPCAA(models.Model):
  # grantee_profile = models.ForeignKey(
  #       GranteeProfile,
  #       on_delete=models.CASCADE,
  #       related_name='afpcaa_set',
  #       null=True,  # temporarily allow null
  #       blank=True
  #   )
  unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  afpcaa_first_name = models.CharField('First Name', max_length=150, null=False, blank=False, )
  afpcaa_last_name = models.CharField('Last Name', max_length=150, null=False, blank=False, )
  afpcaa_middle_name = models.CharField('Middle Name', max_length=100, default=None, null=True, blank=True, )
  afpcaa_ext_name = models.CharField('Extension Name', max_length=100, default=None, null=True, blank=True, )
  afpcaa_office = models.ForeignKey('home.Office', verbose_name='Office', default=None, null=True, blank=False, related_name='afpcaa_office', on_delete=models.SET_NULL, )
  afpcaa_rank = models.ForeignKey('home.Rank', verbose_name='Rank', default=None, null=True, blank=False, related_name='afpcaa_rank', on_delete=models.SET_NULL, )
  afpcaa_bos = models.ForeignKey('home.BOS', verbose_name='BOS', default=None, null=True, blank=False, related_name='afpcaa_bos', on_delete=models.SET_NULL, )
  afpsn = models.CharField(verbose_name='AFPSN', max_length=20, default=None, null=True, blank=True, )
  afpcaa_mil_status = models.ForeignKey('home.MilStatus', verbose_name='Military Status', default=None, null=True, blank=True, related_name='afpcaa_mil_status', on_delete=models.SET_NULL, )
  afpcaa_classification = models.ForeignKey(AFPCAAClassification, verbose_name='Classification', default=None, null=True, blank=True, related_name='afpcaa_classification_class', on_delete=models.CASCADE, )
  afpcaa_phone_number = models.CharField(verbose_name='Phone Number', max_length=20, default=None, null=True, blank=True, )
  afpcaa_cp_number = models.CharField(verbose_name='Cellphone Number', max_length=20, default=None, null=True, blank=True, )
  afpcaa_email = models.EmailField(verbose_name='Email Address', max_length=254, default=None, null=True, blank=True, )
  afpcaa_dod = models.DateField(verbose_name='Date of Death', default=None, null=True, blank=True, )
  afpcaa_dob = models.DateField(verbose_name='Date of Birth', default=None, null=True, blank=True, )
  afpcaa_pob = models.CharField(verbose_name='Place of Birth', max_length=255, default=None, null=True, blank=True, )
  CIVIL_STATUS_CHOICES = (
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Widowed', 'Widowed'),
    ('Separated', 'Separated'),
  )
  afpcaa_civil_status = models.CharField(verbose_name='Civil Status', max_length=100, choices=CIVIL_STATUS_CHOICES, default=None, null=True, blank=True, )
  SEX_CHOICES = (
    ('Male', 'Male'),
    ('Female', 'Female'),
  )
  afpcaa_sex = models.CharField(verbose_name='Sex', max_length=20, choices=SEX_CHOICES, default=None, null=True, blank=True, )
  is_solo = models.BooleanField(verbose_name='Is Solo Parent', null=False, blank=False, default=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='afpcaa_updatedby', )
  
  def __str__(self):
    str = ""
    if self.afpcaa_rank:
      str += self.afpcaa_rank.rank + " "
    if self.afpcaa_first_name:
      str += self.afpcaa_first_name + " "
    if self.afpcaa_middle_name:
      initials = ''.join(name[0].upper() for name in self.afpcaa_middle_name.split())
      str += initials + " "
    if self.afpcaa_last_name:
      str += self.afpcaa_last_name + " "
    if self.afpcaa_ext_name:
      str += self.afpcaa_ext_name + " "
    if self.afpsn:
      str += self.afpsn + " "
    if self.afpcaa_bos:
      str += self.afpcaa_bos.bos + " "
    if self.afpcaa_rank and self.afpcaa_rank.type == "Officer":
      str = str.upper()
    return f"{str.strip()}"
  @property
  def afpcaa(self):
      return str(self)
  
  class Meta:
    verbose_name = "AFPCAA Member"
    verbose_name_plural = "AFPCAA Members"
    # ordering = ('created_at', )

class Dependent(CommonInfo):
  unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  afpcaa_member = models.ForeignKey(AFPCAA, verbose_name='AFP/CAA Member', default=None, null=True, blank=True, related_name='dependent_afpcaa', on_delete=models.CASCADE, )
  full_name = models.CharField('Full Name', max_length=255, default=None, null=True, blank=True, )
  dob = models.DateField(verbose_name='Date of Birth', default=None, null=True, blank=True, )
  year_level = models.CharField(verbose_name='Year Level', max_length=255, default=None, null=True, blank=True, )
  educ_program = models.ForeignKey(Program, verbose_name='Educational Program', default=None, null=True, blank=True, related_name='dependent_program', on_delete=models.RESTRICT, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_dependent', )
  
  def __str__(self):
    return f"{self.full_name}"
  
  class Meta:
    verbose_name = "Dependent"
    verbose_name_plural = "Dependents"
    ordering = ('created_at', )

class Guardian(CommonInfo):
  unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  guardian_first_name = models.CharField('First Name', max_length=150, null=False, blank=False, )
  guardian_last_name = models.CharField('Last Name', max_length=150, null=False, blank=False, )
  guardian_middle_name = models.CharField('Middle Name', max_length=100, default=None, null=True, blank=True, )
  guardian_ext_name = models.CharField('Extension Name', max_length=100, default=None, null=True, blank=True, )
  guardian_mailing_address = models.CharField(verbose_name='Mailing Address', max_length=1000, default=None, null=True, blank=True, )
  guardian_provincial_address = models.CharField(verbose_name='Provincial Address', max_length=1000, default=None, null=True, blank=True, )
  guardian_email = models.EmailField(verbose_name='Email Address', max_length=254, default=None, null=True, blank=True, )
  guardian_phone_number = models.CharField(verbose_name='Phone Number', max_length=20, default=None, null=True, blank=True, )
  guardian_cp_number = models.CharField(verbose_name='Cellphone Number', max_length=20, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_guardian', )
  
  def __str__(self):
    str = ""
    if self.guardian_first_name:
      str += self.guardian_first_name + " "
    if self.guardian_middle_name:
      initials = ''.join(name[0].upper() for name in self.guardian_middle_name.split())
      str += initials + " "
    if self.guardian_last_name:
      str += self.guardian_last_name + " "
    if self.guardian_ext_name:
      str += self.guardian_ext_name + " "
    return f"{str.strip()}"

  @property
  def guardian(self):
      return str(self)
  
  class Meta:
    verbose_name = "Guardian"
    verbose_name_plural = "Guardians"
    ordering = ('created_at', )


