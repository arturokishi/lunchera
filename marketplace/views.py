from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from django.db import models
from .models import PaqueteSorprendente, Pedido, Resena, Favorito
from accounts.models import User
import json


def home_view(request):
    """Homepage with featured packages (public)"""
    
    paquetes_destacados = PaqueteSorprendente.objects.filter(
        estado='activo'
    ).select_related('negocio')[:6]
    
    total_restaurantes = User.objects.filter(
        user_type='negocio', 
        es_verificado=True,
        paquetes__estado='activo'
    ).distinct().count()
    
    total_paquetes = PaqueteSorprendente.objects.filter(estado='activo').count()
    total_kg = total_paquetes * 2
    
    context = {
        'paquetes_destacados': paquetes_destacados,
        'total_restaurantes': total_restaurantes,
        'total_paquetes': total_paquetes,
        'total_kg': total_kg,
    }
    return render(request, 'home.html', context)

class PaqueteListView(ListView):
    model = PaqueteSorprendente
    template_name = 'marketplace/paquete_list.html'
    context_object_name = 'paquetes'
    
    def get_queryset(self):
        # For restaurant users, only show THEIR packages
        if self.request.user.is_authenticated and self.request.user.user_type == 'negocio':
            queryset = PaqueteSorprendente.objects.filter(negocio=self.request.user)
        else:
            queryset = PaqueteSorprendente.objects.filter(estado='activo')
        
        # Search filter
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(titulo__icontains=search)
        
        # Tipo de comida filter
        tipo = self.request.GET.get('tipo_comida')
        if tipo:
            queryset = queryset.filter(tipo_comida=tipo)
        
        # Filter by restaurant (only for customers)
        negocio_id = self.request.GET.get('negocio')
        if negocio_id and self.request.user.user_type != 'negocio':
            queryset = queryset.filter(negocio_id=negocio_id)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Only show other restaurants to customers, not to business owners
        if not self.request.user.is_authenticated or self.request.user.user_type != 'negocio':
            context['negocios'] = User.objects.filter(user_type='negocio', es_verificado=True)
        return context


@login_required
def restaurant_dashboard(request):
    """Dashboard para dueños de negocio"""


    
    if request.user.user_type != 'negocio':
        messages.error(request, 'No tienes acceso a esta página')
        return redirect('/')
    
    # Get user's surplus bags (no slicing before filtering)
    paquetes = PaqueteSorprendente.objects.filter(negocio=request.user).order_by('-creado_en')
    paquetes_activos = paquetes.filter(estado='activo').count()
    paquetes_totales = paquetes.count()
    
    # Get orders for user's business - filter first, then slice
    pedidos = Pedido.objects.filter(paquete__negocio=request.user).order_by('-creado_en')
    pedidos_pendientes = pedidos.filter(estado='pagado').count()
    pedidos_completados = pedidos.filter(estado='recogido').count()
    
    # Slice AFTER counting (create a new queryset for display)
    pedidos_recientes = pedidos[:20]
    
    # Calculate earnings
    pedidos_completados_qs = pedidos.filter(estado='recogido')
    total_ganancias = pedidos_completados_qs.aggregate(total=models.Sum('precio_total'))['total'] or 0
    
    # Today's earnings
    hoy = timezone.now().date()
    ganancias_hoy = Pedido.objects.filter(
        paquete__negocio=request.user,
        estado='recogido',
        recogido_en__date=hoy
    ).aggregate(total=models.Sum('precio_total'))['total'] or 0
    
    # Food rescued (approx 2kg per bag)
    kg_rescatados = paquetes.filter(estado='vendido').count() * 2
    
    context = {
        'paquetes': paquetes,
        'paquetes_activos': paquetes_activos,
        'paquetes_totales': paquetes_totales,
        'pedidos': pedidos_recientes,
        'pedidos_pendientes': pedidos_pendientes,
        'pedidos_completados': pedidos_completados,
        'total_ganancias': total_ganancias,
        'ganancias_hoy': ganancias_hoy,
        'kg_rescatados': kg_rescatados,
    }
    
    return render(request, 'marketplace/restaurant_dashboard.html', context)


# Remove this line: @login_required
def customer_map(request):
    """Map view for customers to find nearby restaurants (guest accessible)"""
    
    negocios = User.objects.filter(
        user_type='negocio',
        es_verificado=True,
    ).annotate(
        paquetes_activos=models.Count('paquetes', filter=models.Q(paquetes__estado='activo'))
    ).filter(paquetes_activos__gt=0)
    
    restaurantes_json = []
    for negocio in negocios:
        if negocio.latitud and negocio.longitud:
            restaurantes_json.append({
                'id': negocio.id,
                'nombre': negocio.nombre_negocio,
                'direccion': negocio.direccion_negocio or 'Dirección no especificada',
                'tipo': negocio.tipo_negocio or 'Restaurante',
                'lat': float(negocio.latitud),
                'lng': float(negocio.longitud),
                'paquetes': negocio.paquetes_activos,
            })
    
    context = {
        'negocios': negocios,
        'restaurantes_json': json.dumps(restaurantes_json),
    }
    
    return render(request, 'marketplace/explorar.html', context)


@login_required
def restaurant_list(request):
    """List all restaurants"""
    
    negocios = User.objects.filter(
        user_type='negocio',
        es_verificado=True,
    ).annotate(
        paquetes_activos=models.Count('paquetes', filter=models.Q(paquetes__estado='activo'))
    ).order_by('-paquetes_activos')
    
    return render(request, 'marketplace/restaurant_list.html', {'negocios': negocios})


@login_required
def crear_paquete(request):
    """Create a new surprise bag with image"""
    
    if request.method == 'POST' and request.user.user_type == 'negocio':
        try:
            paquete = PaqueteSorprendente.objects.create(
                negocio=request.user,
                titulo=request.POST.get('titulo'),
                descripcion=request.POST.get('descripcion', ''),
                precio_original=request.POST.get('precio_original'),
                precio_descuento=request.POST.get('precio_descuento'),
                tipo_comida=request.POST.get('tipo_comida', 'otro'),
                cantidad=int(request.POST.get('cantidad', 1)),
                restantes=int(request.POST.get('cantidad', 1)),
                pickup_inicio=request.POST.get('pickup_inicio'),
                pickup_fin=request.POST.get('pickup_fin'),
                hora_limite=request.POST.get('pickup_fin'),
                incluye=request.POST.get('incluye', ''),
            )
            
            # Handle image upload
            if request.FILES.get('imagen_principal'):
                paquete.imagen_principal = request.FILES['imagen_principal']
                paquete.save()
            
            messages.success(request, '¡Paquete creado exitosamente!')
        except Exception as e:
            messages.error(request, f'Error al crear paquete: {e}')
    
    return redirect('restaurant_dashboard')


@login_required
def editar_paquete(request, paquete_id):
    """Edit a surprise bag"""
    
    paquete = get_object_or_404(PaqueteSorprendente, id=paquete_id, negocio=request.user)
    
    if request.method == 'POST':
        paquete.titulo = request.POST.get('titulo', paquete.titulo)
        paquete.descripcion = request.POST.get('descripcion', paquete.descripcion)
        paquete.precio_original = request.POST.get('precio_original', paquete.precio_original)
        paquete.precio_descuento = request.POST.get('precio_descuento', paquete.precio_descuento)
        paquete.tipo_comida = request.POST.get('tipo_comida', paquete.tipo_comida)
        paquete.cantidad = request.POST.get('cantidad', paquete.cantidad)
        paquete.restantes = request.POST.get('restantes', paquete.restantes)
        paquete.pickup_inicio = request.POST.get('pickup_inicio', paquete.pickup_inicio)
        paquete.pickup_fin = request.POST.get('pickup_fin', paquete.pickup_fin)
        paquete.save()
        messages.success(request, '¡Paquete actualizado!')
        return redirect('restaurant_dashboard')
    
    return render(request, 'marketplace/editar_paquete.html', {'paquete': paquete})


@login_required
def eliminar_paquete(request, paquete_id):
    """Delete a surplus bag"""
    
    if request.method == 'POST':
        paquete = get_object_or_404(PaqueteSorprendente, id=paquete_id, negocio=request.user)
        paquete.delete()
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})


@login_required
def confirmar_pedido(request, pedido_id):
    """Confirm that a customer picked up their order"""
    
    pedido = get_object_or_404(Pedido, id=pedido_id, paquete__negocio=request.user)
    pedido.estado = 'recogido'
    pedido.recogido_en = timezone.now()
    pedido.save()
    
    messages.success(request, 'Pedido confirmado como recogido')
    return redirect('restaurant_dashboard')


@login_required
def reservar_paquete(request, paquete_id):
    """Reserve a surprise bag (customer action)"""
    
    paquete = get_object_or_404(PaqueteSorprendente, id=paquete_id, estado='activo')
    
    if paquete.restantes < 1:
        messages.error(request, 'No hay suficientes paquetes disponibles')
        return redirect('paquete_list')
    
    # Create pending order
    pedido = Pedido.objects.create(
        cliente=request.user,
        paquete=paquete,
        cantidad=1,
        precio_unitario=paquete.precio_descuento,
        precio_total=paquete.precio_descuento,
        estado='pendiente',
    )
    
    messages.success(request, f'Paquete reservado! Código de recolección: {pedido.codigo_recoleccion}')
    return redirect('mis_reservas')


@login_required
def mis_reservas(request):
    """View customer's reservations"""
    
    pedidos = Pedido.objects.filter(cliente=request.user).order_by('-creado_en')
    return render(request, 'marketplace/mis_reservas.html', {'pedidos': pedidos})