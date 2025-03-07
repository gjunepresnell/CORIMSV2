from .models import *

def get_settings():
  options = Option.objects.first()
  return options