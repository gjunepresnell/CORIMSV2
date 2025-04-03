from django.http import HttpResponse
from django.shortcuts import  render, redirect
from django.http import Http404
from django.contrib.auth import authenticate


def allowed_users(allowed_roles=[]):
    def decorator(view_func):
        def wrapper_func(request, *args, **kwargs):
            role = request.user.profile.role.role
            if role in allowed_roles:
                return view_func(request, *args, **kwargs)
            else:
                raise Http404("This page does not exist.")
        return wrapper_func
    return decorator