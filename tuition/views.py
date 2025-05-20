from django.shortcuts import render
from django.template.loader import render_to_string

from django.conf import settings
from django.core.files.storage import default_storage

# Create your views here.
from django.shortcuts import render, redirect
from .models import *
from .forms import *
from django import forms

from home.functions import *
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from ajax_datatable.views import AjaxDatatableView
from django.contrib.auth.models import Permission
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.utils.dateparse import parse_date
from django.utils import timezone
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalDeleteView
)

from application.models import Application

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from datetime import datetime
from django.views.generic import ListView
from django.db.models import Q
from django.views.generic.edit import (
  CreateView, UpdateView
)

from django.urls import reverse

# 
# Create your views here.
@login_required(login_url='login')

def tuition(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Tuition',
    'title' : 'Tuition',
    'uri' : 'tuition',
    'options': get_settings(),
    
  }
  return render(request, template, context)

class TuitionAjaxDatatableView(AjaxDatatableView):
  model = TuitionFee
  title = 'Tuition Fee'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'application', 'visible': True, },
    {'name': 'tuition_source', 'visible': True, },
    {'name': 'credit1', 'visible': True, },
    {'name': 'credit2', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return