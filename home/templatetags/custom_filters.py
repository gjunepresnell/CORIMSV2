import os
from django import template
from home.models import Profile

register = template.Library()

@register.filter('has_role')
def has_role(user, role_name):
    role_names = role_name.split(',')
    profile = Profile.objects.filter(user=user).first()
    for role_name in role_names:
        if profile.role.role==role_name.strip():
            return True
    return False