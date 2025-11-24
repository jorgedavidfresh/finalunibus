from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_http_methods
from django.views.decorators.cache import cache_page
from django.db.models import Prefetch
from django.contrib.auth.decorators import login_required
from rutas.models import Ruta, Parada, RutaParada, ParadaFavorita
from buses.models import Bus, UbicacionBus
from django.utils import timezone
from datetime import timedelta


def index(request):
    rutas = Ruta.objects.prefetch_related('paradas').all()
    buses = Bus.objects.prefetch_related('ubicaciones').all()
    paradas = Parada.objects.all()
    return render(request, 'frontend/index.html', {'rutas': rutas, 'buses': buses, 'paradas': paradas})


def ruta_list(request):
    rutas = Ruta.objects.prefetch_related('paradas').all()
    paradas = Parada.objects.all()
    return render(request, 'frontend/ruta_list.html', {'rutas': rutas, 'paradas': paradas})


def ruta_detail(request, pk):
    ruta = get_object_or_404(
        Ruta.objects.prefetch_related(
            Prefetch('rutaparada_set',
                    queryset=RutaParada.objects.select_related('parada').order_by('orden'),
                    to_attr='paradas_ordenadas')
        ),
        pk=pk
    )

    # Crear lista de paradas con datos adicionales
    paradas_data = []
    for rp in ruta.paradas_ordenadas:
        parada = rp.parada
        paradas_data.append({
            'id': parada.id,
            'orden': rp.orden,
            'nombre': parada.nombre,
            'descripcion': parada.descripcion,
            'latitud': parada.latitud,
            'longitud': parada.longitud,
            'tipo': parada.tipo,
            'tipo_display': parada.get_tipo_display(),
            'tiempo_estimado': parada.tiempo_estimado,
            'activa': parada.activa,
            'rutas_count': parada.get_rutas_count()
        })

    buses = ruta.buses.prefetch_related('ubicaciones').all()
    all_paradas = Parada.objects.exclude(id__in=ruta.paradas.values_list('id', flat=True))
    context = {
        'ruta': ruta,
        'paradas': paradas_data,
        'total_paradas': len(paradas_data),
        'buses': buses,
        'all_paradas': all_paradas
    }
    return render(request, 'frontend/ruta_detail.html', context)


def bus_list(request):
    buses = Bus.objects.prefetch_related('ubicaciones').all()
    return render(request, 'frontend/bus_list.html', {'buses': buses})


def bus_detail(request, pk):
    bus = get_object_or_404(Bus.objects.prefetch_related('ubicaciones'), pk=pk)
    ultima = bus.ubicaciones.first()  # ordered by -fecha_hora
    return render(request, 'frontend/bus_detail.html', {'bus': bus, 'ultima': ultima})


@require_GET
@cache_page(30)  # Cache por 30 segundos
def api_bus_locations(request):
    """API endpoint para obtener ubicaciones de buses en tiempo real"""
    # Obtener buses activos (con ubicación en las últimas 2 horas)
    cutoff_time = timezone.now() - timedelta(hours=2)
    buses_activos = Bus.objects.filter(
        ubicaciones__fecha_hora__gte=cutoff_time
    ).prefetch_related(
        'ubicaciones',
        'ruta_actual'
    ).distinct()

    data = []
    for bus in buses_activos:
        ultima_ubicacion = bus.ubicaciones.first()
        if ultima_ubicacion:
            data.append({
                'id': bus.id,
                'placa': bus.placa,
                'latitud': ultima_ubicacion.latitud,
                'longitud': ultima_ubicacion.longitud,
                'fecha_hora': ultima_ubicacion.fecha_hora.isoformat(),
                'ruta': bus.ruta_actual.nombre_ruta if bus.ruta_actual else None,
                'conductor': bus.conductor.get_full_name() if bus.conductor else None,
                'capacidad': bus.capacidad
            })

    return JsonResponse({'buses': data})


@require_GET
def api_routes_geojson(request):
    """API endpoint para obtener rutas en formato GeoJSON"""
    rutas = Ruta.objects.prefetch_related('paradas').all()

    features = []
    for ruta in rutas:
        ruta_paradas = ruta.paradas.through.objects.filter(
            ruta=ruta
        ).select_related('parada').order_by('orden')

        coordinates = []
        for rp in ruta_paradas:
            parada = rp.parada
            coordinates.append([parada.longitud, parada.latitud])

        if coordinates:
            features.append({
                "type": "Feature",
                "properties": {
                    "id": ruta.id,
                    "name": ruta.nombre_ruta,
                    "color": ruta.color or "#007bff",
                    "description": ruta.descripcion
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": coordinates
                }
            })

    geojson = {
        "type": "FeatureCollection",
        "features": features
    }

    return JsonResponse(geojson)


@login_required
@require_GET
def api_paradas_favoritas(request):
    """Listado de paradas favoritas del usuario autenticado"""
    favoritos = ParadaFavorita.objects.select_related('parada').filter(usuario=request.user)
    data = []
    for favorito in favoritos:
        parada = favorito.parada
        data.append({
            'id': parada.id,
            'nombre': parada.nombre,
            'codigo': parada.codigo,
            'zona': parada.zona,
            'latitud': parada.latitud,
            'longitud': parada.longitud,
            'estado': parada.estado,
            'prioridad': parada.prioridad,
            'amenidades': parada.amenidades,
            'tiempo_espera_promedio': parada.tiempo_espera_promedio,
            'favorito_desde': favorito.creado_en.isoformat(),
        })
    return JsonResponse({'favoritas': data})


@require_GET
def api_parada_estadisticas(request, pk):
    """Histórico resumido de estadísticas para una parada"""
    parada = get_object_or_404(Parada, pk=pk)
    try:
        limit = int(request.GET.get('limit', 30))
    except (TypeError, ValueError):
        limit = 30
    limit = max(1, min(limit, 60))

    stats = parada.estadisticas.order_by('-fecha')[:limit]
    data = [{
        'fecha': stat.fecha.isoformat(),
        'tiempo_espera_promedio': stat.tiempo_espera_promedio,
        'pasajeros_promedio': stat.pasajeros_promedio,
        'incidencias': stat.incidencias,
    } for stat in stats]

    parada_data = {
        'id': parada.id,
        'nombre': parada.nombre,
        'codigo': parada.codigo,
        'zona': parada.zona,
        'estado': parada.estado,
        'prioridad': parada.prioridad,
    }

    return JsonResponse({'parada': parada_data, 'estadisticas': data})


@login_required
@require_http_methods(["POST"])
def api_parada_toggle_favorito(request, pk):
    """Agregar o quitar una parada del listado de favoritos"""
    parada = get_object_or_404(Parada, pk=pk)
    favorito, created = ParadaFavorita.objects.get_or_create(usuario=request.user, parada=parada)

    if created:
        data = {
            'favorito': True,
            'parada_id': parada.id,
            'total_favoritos': ParadaFavorita.objects.filter(usuario=request.user).count(),
        }
        return JsonResponse(data, status=201)

    favorito.delete()
    data = {
        'favorito': False,
        'parada_id': parada.id,
        'total_favoritos': ParadaFavorita.objects.filter(usuario=request.user).count(),
    }
    return JsonResponse(data)
