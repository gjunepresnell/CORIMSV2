from .models import *
from django.shortcuts import render, redirect
from django.contrib.auth.models import User, Group

def get_settings():
  options = Option.objects.first()
  return options

def groups_str(groups):
  return ', '.join([group.name for group in groups])

def format_currency(amount):
    return '₱{:,.2f}'.format(amount)