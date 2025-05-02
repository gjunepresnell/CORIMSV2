from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.http import HttpResponse
from .forms import *
from home.functions import *
from home.decorators import *
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalDeleteView
)

# Tuition Source Module
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
def tuition_source_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Tuition Source',
    'uri' : 'tuition-source',
    'options': get_settings(),
  }
  return render(request, template, context)

class TuitionSourceAjaxDatatableView(AjaxDatatableView):
  model = TuitionSource
  title = 'Tuition Source'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'tuition_name', 'visible': True, },
    {'name': 'is_active', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class TuitionSourceCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = TuitionSourceModelForm
  success_message = 'Tuition Source was successfully created.'
  success_url = reverse_lazy('tuition-source')
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionSourceCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition Source'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class TuitionSourceUpdateView(BSModalUpdateView):
  model = TuitionSource
  template_name = 'layouts/form-data.html'
  form_class = TuitionSourceModelForm
  success_message = 'Tuition Source was successfully updated.'
  success_url = reverse_lazy('tuition-source')

  def form_valid(self, form):
    # Set the updated_by field to the current user
    form.instance.updated_by = self.request.user
    return super().form_valid(form)
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionSourceUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition Source'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class TuitionSourceDeleteView(BSModalDeleteView):
  model = TuitionSource
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Tuition Source was successfully deleted.'
  success_url = reverse_lazy('tuition-source')
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionSourceDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition Source'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.tuition_name 
    return ctx
  

  # Stipend Source Module
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
def stipend_source_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Stipend Source',
    'uri' : 'stipend-source',
    'options': get_settings(),
  }
  return render(request, template, context)

class StipendSourceAjaxDatatableView(AjaxDatatableView):
  model = StipendSource
  title = 'Stipend Source'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'stipend_name', 'visible': True, },
    {'name': 'is_active', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class StipendSourceCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = StipendSourceModelForm
  success_message = 'Stipend Source was successfully created.'
  success_url = reverse_lazy('stipend-source')
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendSourceCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipend Source'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class StipendSourceUpdateView(BSModalUpdateView):
  model = StipendSource
  template_name = 'layouts/form-data.html'
  form_class = StipendSourceModelForm
  success_message = 'Stipend Source was successfully updated.'
  success_url = reverse_lazy('stipend-source')

  def form_valid(self, form):
    # Set the updated_by field to the current user
    form.instance.updated_by = self.request.user
    return super().form_valid(form)
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendSourceUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipend Source'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class StipendSourceDeleteView(BSModalDeleteView):
  model = StipendSource
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Stipend Source was successfully deleted.'
  success_url = reverse_lazy('stipend-source')
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendSourceDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipend Source'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.stipend_name 
    return ctx



#Cards
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
def cards_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Cards',
    'uri' : 'cards',
    'options': get_settings(),
  }
  return render(request, template, context)

class CardsAjaxDatatableView(AjaxDatatableView):
  model = Cards
  title = 'Cards'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'card_name', 'visible': True, },
    {'name': 'code', 'visible': True, },
    {'name': 'type', 'visible': True, },
    {'name': 'is_active', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class CardsCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = CardsModelForm
  success_message = 'Card was successfully created.'
  success_url = reverse_lazy('cards')
  
  def get_context_data(self, **kwargs):
    ctx = super(CardsCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Cards'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class CardsUpdateView(BSModalUpdateView):
  model = Cards
  template_name = 'layouts/form-data.html'
  form_class = CardsModelForm
  success_message = 'Card was successfully updated.'
  success_url = reverse_lazy('cards')

  def form_valid(self, form):
    # Set the updated_by field to the current user
    form.instance.updated_by = self.request.user
    return super().form_valid(form)
  
  def get_context_data(self, **kwargs):
    ctx = super(CardsUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Cards'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class CardsDeleteView(BSModalDeleteView):
  model = Cards
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Card was successfully deleted.'
  success_url = reverse_lazy('cards')
  
  def get_context_data(self, **kwargs):
    ctx = super(CardsDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Cards'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.card_name 
    return ctx
  






    # Batch File Module
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
def batch_file_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Batch File',
    'uri' : 'batch-file',
    'options': get_settings(),
  }
  return render(request, template, context)

class BatchFileAjaxDatatableView(AjaxDatatableView):
  model = BatchFile
  title = 'Batch File'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'batch_file', 'visible': True, },
    {'name': 'is_active', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class BatchFileCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = BatchFileModelForm
  success_message = 'Batch File was successfully created.'
  success_url = reverse_lazy('batch-file')
  
  def get_context_data(self, **kwargs):
    ctx = super(BatchFileCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Batch File'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class BatchFileUpdateView(BSModalUpdateView):
  model = BatchFile
  template_name = 'layouts/form-data.html'
  form_class = BatchFileModelForm
  success_message = 'Batch File was successfully updated.'
  success_url = reverse_lazy('batch-file')

  def form_valid(self, form):
    # Set the updated_by field to the current user
    form.instance.updated_by = self.request.user
    return super().form_valid(form)
  
  def get_context_data(self, **kwargs):
    ctx = super(BatchFileUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Batch File'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class BatchFileDeleteView(BSModalDeleteView):
  model = BatchFile
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Batch File was successfully deleted.'
  success_url = reverse_lazy('batch-file')
  
  def get_context_data(self, **kwargs):
    ctx = super(BatchFileDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Batch File'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.batch_file
    return ctx