from django.db import models
from home.models import *
from django.contrib.auth.models import User
import uuid
from phil_loc.models import PhAddress

class CommonInfo(models.Model):
  unique_id = models.UUIDField(default=uuid.uuid4, unique=True)
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )


class MilStatus(CommonInfo):
  STATUS = (
    ('KIA', 'KIA'),
    ('CDD-C', 'CDD-C'),
    ('CDD-NC', 'CDD-NC'),
    ('LOD', 'LOD'),
    ('Active', 'Active'),
    ('Ret', 'Ret'),
    ('CHR', 'CHR'),
  )
  status = models.CharField('Status', max_length=20, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active?', default=True )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_milstatus', )
  
  def __str__(self):
    return f"{self.status}"
  
  class Meta:
    verbose_name = "Military Status"
    verbose_name_plural = "Military Status"
    ordering = ('created_at', )


class GranteeProfile(CommonInfo):
  office = models.ForeignKey(Office, verbose_name='Office', default=None, null=True, blank=True, related_name='granteeprofile_office', on_delete=models.RESTRICT, )
  rank = models.ForeignKey(Rank, verbose_name='Rank', default=None, null=True, blank=True, related_name='granteeprofile_rank', on_delete=models.RESTRICT, )
  bos = models.ForeignKey(BOS, verbose_name='BOS', default=None, null=True, blank=True, related_name='granteeprofile_bos', on_delete=models.RESTRICT, )
  grantee_afpcaa = models.ForeignKey('grantees.AFPCAA', verbose_name='AFP/CAA Member', default=None, null=True, blank=True, related_name='granteeprofile_afpcaa', on_delete=models.RESTRICT, )
  grantee_guardian = models.ForeignKey('grantees.Guardian', verbose_name='Guardian', default=None, null=True, blank=True, related_name='granteeprofile_guardian', on_delete=models.RESTRICT, )
  firstname = models.CharField('First Name', max_length=150, default=None, null=True, blank=True, )
  lastname = models.CharField('First Name', max_length=150, default=None, null=True, blank=True, )
  middle_name = models.CharField('Middle Name', max_length=100, default=None, null=True, blank=True, )
  ext_name = models.CharField('Extension Name', max_length=100, default=None, null=True, blank=True, )
  picture = models.ImageField('Picture', default='default-profile-user.png', upload_to='pictures', null=True, blank=True, )
  afpcaa_relationship = models.CharField(verbose_name='Relationship', max_length=20, default=None, null=True, blank=True, )  
  complete_address = models.CharField(verbose_name='Complete Address', max_length=1000, default=None, null=True, blank=True, )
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
    ('M', 'M'),
    ('F', 'F'),
  )
  sex = models.CharField(verbose_name='Sex', max_length=2, choices=SEX_CHOICES, default=None, null=True, blank=True, )  
  region = models.CharField(verbose_name='Region', max_length=100, default=None, null=True, blank=True, )
  province = models.CharField(verbose_name='Province', max_length=100, default=None, null=True, blank=True, )
  municipality = models.CharField(verbose_name='Municipality', max_length=100, default=None, null=True, blank=True, )
  barangay = models.CharField(verbose_name='Barangay', max_length=100, default=None, null=True, blank=True, )
  street = models.CharField(verbose_name='Street', max_length=100, default=None, null=True, blank=True, )
  house_number = models.CharField(verbose_name='House Number', max_length=20, default=None, null=True, blank=True, )
  zip_code = models.CharField(verbose_name='ZIP Code', max_length=20, default=None, null=True, blank=True, )
  mailing_address = models.CharField(verbose_name='Mailing Address', max_length=100, default=None, null=True, blank=True, )
  provincial_address = models.CharField(verbose_name='Provincial Address', max_length=100, default=None, null=True, blank=True, )
  phone_number = models.CharField(verbose_name='Phone Number', max_length=20, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='granteeprofile_updatedby', )
  
  def __str__(self):
    full_name = ""  # Renamed variable to avoid conflicts with the built-in `str`
    
    if self.rank:
        full_name += self.rank.rank + " "
    if self.firstname:
        full_name += self.firstname + " "
    if self.middle_name:
        initials = ''.join(name[0].upper() for name in self.middle_name.split())
        full_name += initials + " "
    if self.lastname:
        full_name += self.lastname + " "
    if self.ext_name:
        full_name += self.ext_name + " "
    if self.bos:
        full_name += self.bos.bos + " "
    if self.rank and self.rank.type == "Officer":
        full_name = full_name.upper()
    
    return full_name.strip()  # Removed unnecessary f-string
  
  def user_level(self):
    if self.user.is_superuser:
      return "Superuser"
    else:
      return self.user.groups.all()[0]
  
  class Meta:
    verbose_name = "GranteeProfile"
    verbose_name_plural = "GranteeProfiles"
    ordering = ('created_at', )


class Classification(CommonInfo):
  CLASSIFICATIONS = (
    ('Officer', 'Officer'),
    ('EP', 'EP'),
    ('CAFGUAA', 'CAFGUAA'),
    ('Cadet', 'Cadet'),
    ('CHR', 'CHR'),
  )
  afpcaa_classification = models.CharField('Classification', max_length=20, null=False, blank=False, )
  is_active = models.BooleanField(verbose_name='Is Active?', default=True )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_classification', )
  
  def __str__(self):
    return f"{self.afpcaa_classification}"
  
  class Meta:
    verbose_name = "Classification"
    verbose_name_plural = "Classifications"
    ordering = ('created_at', )

class AFPCAA(CommonInfo):
  afpcaa_first_name = models.CharField('First Name', max_length=150, null=False, blank=False, )
  afpcaa_last_name = models.CharField('Last Name', max_length=150, null=False, blank=False, )
  afpcaa_middle_name = models.CharField('Middle Name', max_length=100, default=None, null=True, blank=True, )
  afpcaa_ext_name = models.CharField('Extension Name', max_length=100, default=None, null=True, blank=True, )
  afpcaa_office = models.ForeignKey('home.Office', verbose_name='Office', default=None, null=True, blank=True, related_name='afpcaa_office', on_delete=models.SET_NULL, )
  afpcaa_rank = models.ForeignKey('home.Rank', verbose_name='Rank', default=None, null=True, blank=True, related_name='afpcaa_rank', on_delete=models.SET_NULL, )
  afpcaa_bos = models.ForeignKey('home.BOS', verbose_name='BOS', default=None, null=True, blank=True, related_name='afpcaa_bos', on_delete=models.SET_NULL, )
  afpsn = models.CharField(verbose_name='AFPSN', max_length=20, default=None, null=True, blank=True, )
  afpcaa_mil_status = models.ForeignKey(MilStatus, verbose_name='Military Status', default=None, null=True, blank=True, related_name='afpcaa_mil_status', on_delete=models.SET_NULL, )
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
    ('M', 'M'),
    ('F', 'F'),
  )
  afpcaa_sex = models.CharField(verbose_name='Sex', max_length=2, choices=SEX_CHOICES, default=None, null=True, blank=True, )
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
  
  class Meta:
    verbose_name = "AFP/CAA Member"
    verbose_name_plural = "AFP/CAA Members"
    ordering = ('created_at', )

class Dependent(CommonInfo):
  afpcaa_member = models.ForeignKey(AFPCAA, verbose_name='AFP/CAA Member', default=None, null=True, blank=True, related_name='dependent_afpcaa', on_delete=models.RESTRICT, )
  full_name = models.CharField('Full Name', max_length=255, null=False, blank=False, )
  dob = models.DateField(verbose_name='Date of Birth', default=None, null=True, blank=True, )
  year_level = models.CharField(verbose_name='Year Level', max_length=255, default=None, null=True, blank=True, )
  educ_program = models.CharField(verbose_name='Educational Program', max_length=255, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_dependent', )
  
  def __str__(self):
    return f"{self.full_name}"
  
  class Meta:
    verbose_name = "Dependent"
    verbose_name_plural = "Dependents"
    ordering = ('created_at', )

class Guardian(CommonInfo):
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
  
  class Meta:
    verbose_name = "Guardian"
    verbose_name_plural = "Guardians"
    ordering = ('created_at', )

class School(CommonInfo):
  name = models.CharField('School Name', max_length=150, null=False, blank=False, )
  address = models.CharField(verbose_name='School Address', max_length=1000, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_school', )
  
  def __str__(self):
    return f"{self.name}"
  
  class Meta:
    verbose_name = "School"
    verbose_name_plural = "Schools"
    ordering = ('created_at', )

class Application(CommonInfo):
  profile = models.ForeignKey('home.Profile', verbose_name='Profile', null=False, blank=False, related_name='application_profile', on_delete=models.RESTRICT, )
  app_school = models.ForeignKey(School, verbose_name='School', default=None, null=True, blank=True, related_name='application_school', on_delete=models.RESTRICT, )
  date_applied = models.DateField(verbose_name='Date Applied', default=None, null=True, blank=True, )
  date_approved = models.DateField(verbose_name='Date Approved', default=None, null=True, blank=True, )
  schoolyr_applied = models.CharField('School Year Applied', max_length=20, default=None, null=True, blank=True, )
  schoolyr_approved = models.CharField('School Year Approved', max_length=20, default=None, null=True, blank=True, )
  educ_level = models.CharField('Educational Level', max_length=100, default=None, null=True, blank=True, )
  educyr_level = models.CharField('Educational Year Level', max_length=100, default=None, null=True, blank=True, )
  course = models.CharField('Course', max_length=100, default=None, null=True, blank=True, )
  gwa = models.CharField('GWA', max_length=100, default=None, null=True, blank=True, )
  y_e_t_graduate_col = models.CharField('y_e_t_graduate_col', max_length=100, default=None, null=True, blank=True, )
  STATUS = (
    ('APPLICANT', 'APPLICANT'),
    ('NEW GRANTEE', 'NEW GRANTEE'),
    ('CONTINUING GRANTEE', 'CONTINUING GRANTEE'),
    ('TRANSFEREE', 'TRANSFEREE'),
    ('REINSTATED', 'REINSTATED'),
    ('GRADUATE', 'GRADUATE'),
    ('INACTIVE GRANTEE', 'INACTIVE GRANTEE'),
    ('TERMINATED OR DISCONTINUANCE', 'TERMINATED OR DISCONTINUANCE'),
  )
  status = models.CharField('Application Status', max_length=100, null=False, blank=False, choices=STATUS )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_application', )
  
  def __str__(self):
    return f"{self.name}"
  
  class Meta:
    verbose_name = "School"
    verbose_name_plural = "Schools"
    ordering = ('created_at', )


#================================Addresses=================================

class Region(models.Model):
  name = models.CharField(max_length=255)
  psgc_code = models.CharField(max_length=20, unique=True)
  reg_code = models.CharField(max_length=20, unique=True)
  country = models.CharField(max_length=50, default="Philippines")
    
  def __str__(self):
      return self.region

  class Meta:
    verbose_name = "Region"
    verbose_name_plural = "Regions"



class Province(models.Model):
    name = models.CharField(max_length=255)
    psgc_code = models.CharField(max_length=20, unique=True)
    prov_code = models.CharField(max_length=20, unique=True)
    reg_code = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='provinces')
    
    def __str__(self):
        return self.name

class Municipality(models.Model):
    name = models.CharField(max_length=255)
    psgc_code = models.CharField(max_length=20, unique=True)
    city_mun_code = models.CharField(max_length=20, unique=True)
    prov_code = models.ForeignKey(Province, on_delete=models.CASCADE, related_name='municipalities')
    reg_code = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='municipalities')
    
    def __str__(self):
        return self.name

class Barangay(models.Model):
    name = models.CharField(max_length=255)
    brgy_code = models.CharField(max_length=20, unique=True)
    city_mun_code = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='barangays')
    prov_code = models.ForeignKey(Province, on_delete=models.CASCADE, related_name='barangays')
    reg_code = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='barangays')
    
    def __str__(self):
        return self.name
