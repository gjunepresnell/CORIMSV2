from django.apps import AppConfig


class GranteesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'grantees'

    def ready(self):
        import grantees.signals