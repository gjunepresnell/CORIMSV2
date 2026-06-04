import os
from django import template
from home.models import Profile

register = template.Library()

_MONTH_NAMES_LIST = [
    'January','February','March','April','May','June',
    'July','August','September','October','November','December'
]

@register.filter('month_name')
def month_name(value):
    """Convert numeric month string ('8') or pass-through full name ('August')."""
    try:
        return _MONTH_NAMES_LIST[int(value) - 1]
    except (ValueError, TypeError, IndexError):
        return value or ''

@register.filter('has_role')
def has_role(user, role_name):
    role_names = role_name.split(',')
    profile = Profile.objects.filter(user=user).first()
    for role_name in role_names:
        if profile.role.role==role_name.strip():
            return True
    return False