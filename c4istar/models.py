from django.db import models
from django.contrib.auth.models import User
import uuid

class CommonInfo(models.Model):
  created_at = models.DateTimeField('Created At', null=False, blank=False, auto_now_add=True, )
  updated_at = models.DateTimeField('Updated At', null=False, blank=False, auto_now=True, )
  
  class Meta:
    abstract = True

class Component(CommonInfo):
  component = models.CharField('Component', unique=True, max_length=100, null=False, blank=False, )
  component_name = models.CharField('Component Name', max_length=500, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_component', )
  
  def __str__(self):
    return self.component
  
  class Meta:
    verbose_name = "Component"
    verbose_name_plural = "Components"
    ordering = ('created_at', )

class ModeProcurement(CommonInfo):
  mode = models.CharField('Mode', unique=True, max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_modeprocurement', )
  
  def __str__(self):
    return self.mode
  
  class Meta:
    verbose_name = "Mode of Procurement"
    verbose_name_plural = "Modes of Procurement"
    ordering = ('created_at', )

class Contractor(CommonInfo):
  name = models.CharField('Contractor', unique=True, max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_contractor', )
  
  def __str__(self):
    return self.name
  
  class Meta:
    verbose_name = "Contractor"
    verbose_name_plural = "Contractors"
    ordering = ('created_at', )

class Status(CommonInfo):
  status = models.CharField('Status', unique=True, max_length=100, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_status', )
  
  def __str__(self):
    return self.status
  
  class Meta:
    verbose_name = "Status"
    verbose_name_plural = "Statuses"
    ordering = ('created_at', )

class Project(CommonInfo):
  HORIZON_CHOICES = (
    ('H1', 'H1'),
    ('H2', 'H2'),
  )
  uuid = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
  component = models.ForeignKey(Component, verbose_name='Component', null=False, blank=False, related_name='project_component', on_delete=models.RESTRICT, )
  horizon = models.CharField('Horizon', max_length=10, choices=HORIZON_CHOICES, null=False, blank=False, )
  project_name = models.CharField('Project Name', max_length=255, null=False, blank=False, )
  project_description = models.TextField('Project Description', default=None, null=True, blank=True, )
  abc = models.DecimalField('ABC', max_digits=20, decimal_places=2, default=None, null=True, blank=True, )
  deliverables = models.CharField('Deliverables', max_length=1000, default=None, null=True, blank=True, )
  mode_procurement = models.ForeignKey(ModeProcurement, verbose_name='Mode of Procurement', default=None, null=True, blank=True, related_name='project_modeprocurement', on_delete=models.RESTRICT, )
  contractor = models.ForeignKey(Contractor, verbose_name='Contractor', default=None, null=True, blank=True, related_name='project_contractor', on_delete=models.RESTRICT, )
  overall_status = models.ForeignKey(Status, verbose_name='Status', default=None, null=True, blank=True, related_name='project_status', on_delete=models.RESTRICT, )
  benefits = models.TextField('Project Description', default=None, null=True, blank=True, )
  capabilities = models.TextField('Project Description', default=None, null=True, blank=True, )
  specifications = models.TextField('Project Description', default=None, null=True, blank=True, )
  features = models.TextField('Project Description', default=None, null=True, blank=True, )
  latitude = models.DecimalField('Latitude', max_digits=20, decimal_places=6, default=None, null=True, blank=True, )
  longitude = models.DecimalField('Longitude', max_digits=9, decimal_places=6, default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_project', )

  def __str__(self):
    return self.project_name
  
  class Meta:
    verbose_name        = "Project"
    verbose_name_plural = "Projects"
    ordering = ('created_at', )
    unique_together = ('project_name', 'component', 'horizon', )

class ProjectBackground(CommonInfo):
  project = models.ForeignKey(Project, verbose_name='Project', null=False, blank=False, related_name='projectbackground_project', on_delete=models.CASCADE, )
  date1 = models.DateField('Start Date', default=None, null=True, blank=True, )
  date2 = models.DateField('End Date', default=None, null=True, blank=True, )
  event = models.TextField('Event', null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_projectbackground', )

  def __str__(self):
    return self.project.project_name
  
  class Meta:
    verbose_name        = "Project Background"
    verbose_name_plural = "Project Backgrounds"
    ordering = ('created_at', )

class ImageOverview(CommonInfo):
  project = models.ForeignKey(Project, verbose_name='Project', null=False, blank=False, related_name='imageoverview_project', on_delete=models.CASCADE, )
  picture = models.ImageField('Picture', upload_to='images', null=False, blank=False, )
  caption = models.CharField('Caption', max_length=255, default=None, null=True, blank=True, )
  description = models.TextField('Description', default=None, null=True, blank=True, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_imageoverview', )

  def __str__(self):
    return self.project.project_name
  
  class Meta:
    verbose_name        = "Image Overview"
    verbose_name_plural = "Image Overviews"
    ordering = ('created_at', )

class Specifications(CommonInfo):
  project = models.ForeignKey(Project, verbose_name='Project', null=False, blank=False, related_name='specifications_project', on_delete=models.CASCADE, )
  picture = models.ImageField('Picture', upload_to='images', null=False, blank=False, )
  category = models.CharField('Category', max_length=255, default=None, null=True, blank=True, )
  name = models.CharField('Specification', max_length=255, null=False, blank=False, )
  val = models.CharField('Value', max_length=1000, null=False, blank=False, )
  updated_by = models.ForeignKey(User, verbose_name='Updated By', null=True, blank=True, default=None, on_delete=models.SET_NULL, related_name='updatedby_user_specifications', )

  def __str__(self):
    return self.name
  
  class Meta:
    verbose_name        = "Specifications"
    verbose_name_plural = "Specifications"
    ordering = ('created_at', )