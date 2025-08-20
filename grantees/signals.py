from django.db.models.signals import pre_delete
from django.dispatch import receiver
from .models import GranteeProfile


@receiver(pre_delete, sender=GranteeProfile)
def delete_related_records(sender, instance, **kwargs):
    # Only delete dependents if AFPCAA exists and has a PK
    if instance.grantee_afpcaa and instance.grantee_afpcaa.pk:
        instance.grantee_afpcaa.dependent_afpcaa.all().delete()
       