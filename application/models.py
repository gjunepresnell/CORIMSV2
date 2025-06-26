from django.db import models
from django.db import models
from django.db import models
from django.contrib.auth.models import User
import uuid
from django.core.validators import FileExtensionValidator
import os
from home.models import *
from django.utils.translation import gettext_lazy as _
from grantees.models import *
from uuid import uuid4

class CommonInfo(models.Model):
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )
  
  class Meta:
    abstract = True

    
def get_pending_status():
    return AppStatus.objects.get(app_status="Pending").pk


class Application(CommonInfo):
    unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
    id = models.AutoField(primary_key=True)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="applications_updated")
    profile = models.ForeignKey(GranteeProfile,verbose_name='Grantee Profile',default=None,  null=False, related_name='granteeprofile', on_delete=models.RESTRICT, blank=False)
    program = models.ForeignKey(Program, verbose_name='Program ', default=None,null=False, related_name='program', on_delete=models.RESTRICT,)
    app_school = models.ForeignKey(SchoolList, verbose_name='School ', default=None,related_name='school', on_delete=models.RESTRICT,)
    date_applied = models.DateField(null=False, blank=False)
    date_approved = models.DateField(null=True, blank=True)
    schoolyr_applied = models.CharField(max_length=30, null=True, blank=True)
    schoolyr_approved = models.CharField(max_length=30, null=True, blank=True)
    educ_level = models.ForeignKey(EducLevel, null=True, blank=True, related_name="level", on_delete=models.RESTRICT,)
    educyr_level = models.CharField(max_length=30, null=True, blank=True)
    course = models.CharField(max_length=30, null=True, blank=True)
    gwa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    y_e_t_graduate_col = models.CharField(max_length=30, null=True, blank=True)
    status = models.ForeignKey(AppStatus, null=True, blank=True, related_name="level", on_delete=models.RESTRICT, default=get_pending_status )

    def __str__(self):
        return f"Application {self.id} - {self.status}"

class Attachment(CommonInfo):
  
  updatedby = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_attachment', )
  application = models.ForeignKey(Application, verbose_name='Application', null=False, blank=False, default=None, on_delete=models.CASCADE, related_name='attachment_engagement', )
  filename = models.CharField(verbose_name='Filename', max_length=255, null=False, blank=False, )
  attachment = models.FileField(upload_to='application',verbose_name="Attachment", blank=False, null=False, validators=[FileExtensionValidator(['pdf'])])

  def __str__(self):
    return self.filename
  
  def get_extension(self):
    file = self.attachment
    file_type = file.name.split('/')[1]
		# return file_type
    name, extension = os.path.splitext(file_type)
    return extension
  
  class Meta:
    verbose_name = "Attachment"
    verbose_name_plural = "Attachments"
    ordering = ('created_at', )


class ApplicationLog(models.Model):
    application = models.ForeignKey('Application', on_delete=models.CASCADE, related_name='logs')
    on_delete=models.CASCADE, 
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=100) 
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True, null=True)
  

    def __str__(self):
        return f"{self.timestamp}: {self.user} {self.action} application {self.application.id}"
    





class Records(CommonInfo):
    unique_id = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
    id = models.AutoField(primary_key=True)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="records_updated")
    profile = models.ForeignKey(GranteeProfile,verbose_name='Grantee Profile',default=None,  null=False, related_name='recordprofile', on_delete=models.RESTRICT, blank=False)
    program = models.ForeignKey(Program, verbose_name='Program ', default=None,null=False, related_name='recordprogram', on_delete=models.RESTRICT,)
    app_school = models.ForeignKey(SchoolList, verbose_name='School ', default=None,related_name='recordschool', on_delete=models.RESTRICT,)
    date_applied = models.DateField(null=False, blank=False)
    date_approved = models.DateField(null=True, blank=True)
    schoolyr_applied = models.CharField(max_length=30, null=True, blank=True)
    schoolyr_approved = models.CharField(max_length=30, null=True, blank=True)
    educ_level = models.ForeignKey(EducLevel, null=True, blank=True, related_name="recordlevel", on_delete=models.RESTRICT,)
    educyr_level = models.CharField(max_length=30, null=True, blank=True)
    course = models.CharField(max_length=30, null=True, blank=True)
    gwa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    y_e_t_graduate_col = models.CharField(max_length=30, null=True, blank=True)
    app_status = models.ForeignKey(AppStatus, null=True, blank=True, related_name="recordappstatus", on_delete=models.RESTRICT, default=get_pending_status )
    rec_status = models.ForeignKey(AppStatus, null=True, blank=True, related_name="recordrecstatuslevel", on_delete=models.RESTRICT )
    updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_record', )
  
    def __str__(self):
      return f"Record {self.id} - {self.app_status}"

    class Meta:
      verbose_name = "Record"
      verbose_name_plural = "Records"
      ordering = ('created_at', )