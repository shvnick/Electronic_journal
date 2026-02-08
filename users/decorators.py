from django.contrib.auth.decorators import user_passes_test

def admin_required(view_func):
    def check_admin(user):
        return user.is_authenticated and user.role == 'admin'
    
    actual_decorator = user_passes_test(
        check_admin,
        login_url='/login/',
        redirect_field_name=None
    )
    return actual_decorator(view_func)