from django.shortcuts import render
from django.template.loader import render_to_string
from django.db.models import Q, Prefetch, Count
import os, base64
from django.conf import settings
from django.core.files.storage import default_storage

# Create your views here.
from django.shortcuts import render, redirect
from .models import *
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

from django.views.generic.edit import CreateView
from django.shortcuts import redirect
from django.db import transaction

from ph_geography.models import Municipality, Province, Barangay, Region
from application.models import Application
from easyaudit.models import CRUDEvent, LoginEvent, RequestEvent

from django.urls import reverse

#used in xhtml2pdf
from xhtml2pdf import pisa
from io import BytesIO
import openpyxl
from openpyxl.styles import Font, Alignment


# Audit Logs
@login_required(login_url='login')

def audit_logs(request):
    template = 'pages/audit_logs/audit_logs.html'
    context = {
    'segment' : 'Audit Logs',
    'title' : 'Audit Logs',
    'uri' : 'audit_logs',
    'options': get_settings(),
    
  }
    return render(request, template, context)


class CRUDEventAjaxDatatableView(AjaxDatatableView):
    model = CRUDEvent
    title = 'CRUDEvent'

    initial_order = [["id", "desc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'

    column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'datetime', 'title': 'Date Time', 'className': 'text-center', 'searchable': True},
    {'name': 'user', 'title': 'User', 'className': 'text-center', 'searchable': True},
    {'name': 'event_type', 'title': 'Action Type', 'className': 'text-center', 'searchable': True},
    {'name': 'content_type', 'title': 'Content Type', 'className': 'text-center', 'searchable': True},
    {'name': 'object_id', 'title': 'Object ID', 'className': 'text-center', 'searchable': False},
    {'name': 'object_repr', 'title': 'Object Repr', 'className': 'text-center', 'searchable': True},
    {'name': 'changed_fields', 'title': 'Changed Fields', 'className': 'text-center', 'searchable': True},
]
    
def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    crudevent = self.request.GET.get('crudevent', None)
    if crudevent:
        queryset = queryset.filter(id=crudevent)

    user = self.request.GET.get('user', None)
    if user:
        queryset = queryset.filter(user=user)

    return queryset


class LoginEventAjaxDatatableView(AjaxDatatableView):
    model = LoginEvent
    title = 'LoginEvent'

    initial_order = [["id", "desc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'

    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'datetime', 'title': 'Date Time', 'className': 'text-center', 'searchable': True},
        {'name': 'user', 'title': 'User', 'className': 'text-center', 'searchable': True},
        {'name': 'username', 'title': 'User Name', 'className': 'text-center', 'searchable': True},
        {'name': 'login_type', 'title': 'Login Type', 'className': 'text-center', 'searchable': True},
        {'name': 'remote_ip', 'title': 'IP Address', 'className': 'text-center', 'searchable': True},    
    ]

def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    loginevent = self.request.GET.get('loginevent', None)
    if loginevent:
        queryset = queryset.filter(id=loginevent)

    user = self.request.GET.get('user', None)
    if user:
        queryset = queryset.filter(user=user)

    return queryset


class RequestEventAjaxDatatableView(AjaxDatatableView):
    model = RequestEvent
    title = 'RequestEvent'

    initial_order = [["id", "desc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'

    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'datetime', 'title': 'Date Time', 'className': 'text-center', 'searchable': True},
        {'name': 'user', 'title': 'User', 'className': 'text-center', 'searchable': True},
        {'name': 'method', 'title': 'Method', 'className': 'text-center', 'searchable': True},
        {'name': 'url', 'title': 'Path', 'className': 'text-center', 'searchable': True},
        {'name': 'remote_ip', 'title': 'IP Address', 'className': 'text-center', 'searchable': True},
    ]

def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    requestevent = self.request.GET.get('requestevent', None)
    if requestevent:
        queryset = queryset.filter(id=requestevent)

    user = self.request.GET.get('user', None)
    if user:
        queryset = queryset.filter(user=user)

    return queryset
