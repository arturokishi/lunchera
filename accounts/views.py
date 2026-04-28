from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from .models import User


from django.contrib.auth import logout
from django.shortcuts import redirect

def custom_logout(request):
    logout(request)
    return redirect('/')

def registro_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        user_type = request.POST.get('user_type')
        telefono = request.POST.get('telefono', '')
        
        # Restaurant specific fields
        nombre_negocio = request.POST.get('nombre_negocio', '')
        tipo_negocio = request.POST.get('tipo_negocio', '')
        direccion_negocio = request.POST.get('direccion_negocio', '')
        latitud = request.POST.get('latitud')
        longitud = request.POST.get('longitud')
        
        if password != password2:
            messages.error(request, 'Las contraseñas no coinciden')
            return render(request, 'accounts/registro.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe')
            return render(request, 'accounts/registro.html')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            user_type=user_type,
            telefono=telefono,
            nombre_negocio=nombre_negocio,
            tipo_negocio=tipo_negocio,
            direccion_negocio=direccion_negocio,
            latitud=latitud if latitud else None,
            longitud=longitud if longitud else None,
            es_verificado=True,  # Auto-verify for now
        )
        
        login(request, user)
        
        if user_type == 'negocio':
            messages.success(request, f'¡Bienvenido {nombre_negocio}! Tu negocio ha sido registrado.')
            return redirect('restaurant_dashboard')
        else:
            messages.success(request, '¡Registro exitoso! Bienvenido a Salvado')
            return redirect('/')
    
    return render(request, 'accounts/registro.html')