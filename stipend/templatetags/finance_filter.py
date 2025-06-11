from babel.numbers import format_currency
from django import template

register = template.Library()

@register.filter
def local_currency(value, currency='₱'):
    try:
        return format_currency(value, currency, locale='en_PH')
    except (ValueError, TypeError):
        return value