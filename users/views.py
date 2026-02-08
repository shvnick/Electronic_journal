from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST
from education.models import Grade
from .models import User
from .decorators import admin_required

@csrf_protect
def login_view(request):

    if request.user.is_authenticated:
        return redirect('/')
    
    error = None
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('/')
        else:
            error = True
    
    return render(request, 'users/login.html', {'error': error})

def logout_view(request):
    logout(request)
    return redirect('users:login')

@login_required
def change_password(request):
    error = None
    success = False
    
    if request.method == 'POST':
        current_password = request.POST.get('current_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        # Проверка текущего пароля
        if not check_password(current_password, request.user.password):
            error = "Текущий пароль неверен"       
        # Проверка, что новый пароль не совпадает с текущим
        elif current_password == new_password:
            error = "Новый пароль должен отличаться от текущего"       
        # Проверка совпадения нового пароля и подтверждения
        elif new_password != confirm_password:
            error = "Новый пароль и подтверждение не совпадают"        
        # Проверка минимальной длины пароля
        elif len(new_password) < 6:
            error = "Пароль должен содержать минимум 6 символов"
        
        else:
            request.user.set_password(new_password)
            request.user.save()           
            update_session_auth_hash(request, request.user)        
            success = True
    
    return render(request, 'users/change_password.html', {
        'error': error,
        'success': success
    })

@require_POST
def reset_password(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        user.set_password('password123')
        user.save()
        return JsonResponse({'status': 'success'})
    except:
        return JsonResponse({'status': 'error'})

#рендеринг страницы   
@login_required
def users_dashboard(request):
    context = {
        'students': User.objects.filter(role='student').select_related('grade'),
        'teachers': User.objects.filter(role='teacher'),
        'grades': Grade.objects.all(),
        'title': 'Управление пользователями'
    }
    return render(request, 'users/dashboard.html', context)

@admin_required
def add_user(request):
    grades = Grade.objects.all()
    
    if request.method == 'POST':
        username = request.POST.get('username')
        role = request.POST.get('role')
        
        if username and role:
            try:
                user = User.objects.create_user(
                    username=username,
                    email=request.POST.get('email', ''),
                    first_name=request.POST.get('first_name', ''),
                    last_name=request.POST.get('last_name', ''),
                    role=role
                )
                
                user.patronym = request.POST.get('patronym', '')
                user.phone = request.POST.get('phone', '')
                user.set_password('password123')
                
                if role == 'student':
                    grade_id = request.POST.get('grade')
                    if grade_id:
                        user.grade_id = grade_id
                    user.parent_name = request.POST.get('parent_name', '')
                    user.parent_phone = request.POST.get('parent_phone', '')
                    user.birth_date = request.POST.get('birth_date') or None
                    user.address = request.POST.get('address', '')
                
                elif role == 'teacher':
                    user.specialization = request.POST.get('specialization', '')
                
                user.save()
                return redirect('users:dashboard')
                
            except Exception as e:
                pass
    
    context = {
        'grades': Grade.objects.all(),
        'title': 'Добавить пользователя'
    }
    return render(request, 'users/add_user.html', context)

@admin_required
def edit_user(request, user_id):
    """Страница редактирования пользователя"""
    edit_user = get_object_or_404(User, id=user_id)
    grades = Grade.objects.all()
    
    if request.method == 'POST':
        edit_user.first_name = request.POST.get('first_name', '')
        edit_user.last_name = request.POST.get('last_name', '')
        edit_user.patronym = request.POST.get('patronym', '')
        edit_user.email = request.POST.get('email', '')
        edit_user.phone = request.POST.get('phone', '')
        
        if edit_user.role == 'student':
            grade_id = request.POST.get('grade')
            edit_user.grade_id = grade_id if grade_id else None
            
            edit_user.parent_name = request.POST.get('parent_name', '')
            edit_user.parent_phone = request.POST.get('parent_phone', '')
            edit_user.birth_date = request.POST.get('birth_date') or None
            edit_user.address = request.POST.get('address', '')
        
        elif edit_user.role == 'teacher':
            edit_user.specialization = request.POST.get('specialization', '')
        
        edit_user.save()
        return redirect('users:dashboard')
    
    context = {
        'edit_user': edit_user,
        'grades': grades,
        'title': f'Редактирование пользователя'
    }
    return render(request, 'users/edit_user.html', context)

@admin_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return redirect('users:dashboard')
