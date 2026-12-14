from functools import wraps
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


def role_required(*allowed_roles):
    """Allow access only to users whose Profile role is explicitly permitted."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            profile = getattr(request.user, "profile", None)
            if request.user.is_superuser and "ADMIN" in allowed_roles:
                return view_func(request, *args, **kwargs)
            if profile is None or profile.role not in allowed_roles:
                return HttpResponseForbidden(
                    "You do not have permission to access this page."
                )
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator
