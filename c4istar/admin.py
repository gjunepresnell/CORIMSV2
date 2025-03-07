from django.apps import apps
from django.contrib import admin

app_models = apps.get_app_config('c4istar').get_models()
for model in app_models:
  try:
    admin.site.register(model)

  except Exception:
    pass
