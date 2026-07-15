# Paradigma Funcional - Funciones Puras para Procesamiento de Datos
from functools import reduce
from models.data import DESTINATIONS
from models.logic_rules import verificar_compatibilidad_logica, contar_compatibilidades

# ===== FUNCIONES PURAS =====

def obtener_destino_por_nombre(nombre):
    """Función pura que busca un destino por nombre"""
    return next((d for d in DESTINATIONS if d['name'].lower() == nombre.lower()), None)

def calcular_puntuacion_presupuesto(destino, presupuesto):
    """Función pura: calcula puntuación por compatibilidad de presupuesto"""
    peso = {'economico': 10, 'moderado': 20, 'premium': 30}
    puntos = 0
    
    # Map: asignar puntos a cada presupuesto válido
    puntos_por_presupuesto = list(map(
        lambda p: peso.get(p, 0),
        destino['budget_level']
    ))
    
    # Bonus si el presupuesto exacto está disponible
    if presupuesto in destino['budget_level']:
        puntos += 40
    else:
        # Penalty reducido si hay presupuestos cercanos
        puntos += (max(puntos_por_presupuesto) // 2) if puntos_por_presupuesto else 0
    
    return puntos

def calcular_puntuacion_duracion(destino, dias_viaje):
    """Función pura: calcula puntuación por compatibilidad de duración"""
    dur_min = destino['ideal_duration_min']
    dur_max = destino['ideal_duration_max']
    
    if dur_min <= dias_viaje <= dur_max:
        return 40
    elif dur_min <= dias_viaje <= dur_max + 3:
        return 25
    elif dur_min - 3 <= dias_viaje <= dur_max:
        return 25
    else:
        return 5

def calcular_puntuacion_tipo_viaje(destino, tipos_viaje):
    """Función pura: calcula puntuación por tipos de viaje"""
    # Filter: tipos de viaje que coinciden
    coincidencias = list(filter(
        lambda tipo: tipo in destino['trip_types'],
        tipos_viaje if isinstance(tipos_viaje, list) else [tipos_viaje]
    ))
    
    # Reduce: calcular puntuación total
    puntuacion = reduce(
        lambda acc, tipo: acc + 20,
        coincidencias,
        0
    )
    return min(puntuacion, 40)  # Máximo 40 puntos

def calcular_puntuacion_clima(destino, clima):
    """Función pura: calcula puntuación por clima"""
    return 20 if destino['climate'] == clima else 5

def calcular_puntuacion_actividades(destino, actividades_usuario):
    """Función pura: calcula puntuación por actividades disponibles"""
    # Filter: actividades que el destino ofrece
    actividades_disponibles = list(filter(
        lambda act: act in destino['activities'],
        actividades_usuario if isinstance(actividades_usuario, list) else [actividades_usuario]
    ))
    
    # Reduce: sumar puntos
    puntuacion = reduce(
        lambda acc, act: acc + 15,
        actividades_disponibles,
        0
    )
    return min(puntuacion, 30)  # Máximo 30 puntos

def calcular_puntuacion_grupo(destino, tipo_grupo):
    """Función pura: calcula puntuación por tipo de grupo"""
    return 15 if tipo_grupo in destino['group_types'] else 3

# ===== FUNCIÓN PRINCIPAL DE SCORING =====
def calcular_puntuacion_genero(destino, genero):
    """Función pura: calcula puntuación por género"""
    if 'gender_preferences' in destino and genero in destino['gender_preferences']:
        return 15
    return 0
def calcular_puntuacion_destino(destino, preferencias):
    """
    Función pura: calcula puntuación total de compatibilidad para un destino
    Usa las funciones anteriores de forma composable
    """
    puntuaciones = {
        'presupuesto': calcular_puntuacion_presupuesto(destino, preferencias.get('presupuesto')),
        'duracion': calcular_puntuacion_duracion(destino, preferencias.get('duracion', 7)),
        'tipo_viaje': calcular_puntuacion_tipo_viaje(destino, preferencias.get('tipo_viaje')),
        'clima': calcular_puntuacion_clima(destino, preferencias.get('clima')),
        'actividades': calcular_puntuacion_actividades(destino, preferencias.get('actividades', [])),
        'grupo': calcular_puntuacion_grupo(destino, preferencias.get('grupo')),
        'genero': calcular_puntuacion_genero(destino, preferencias.get('genero')),
    }
    
    # Reduce: sumar todas las puntuaciones
    puntuacion_total = reduce(
        lambda acc, pts: acc + pts,
        puntuaciones.values(),
        0
    )
    
    # Normalizar a porcentaje (máximo es 165)
    porcentaje = min(int((puntuacion_total / 180) * 100), 100)
    
    return {
        'puntuacion_total': puntuacion_total,
        'porcentaje': porcentaje,
        'detalles': puntuaciones
    }

# ===== FUNCIONES DE FILTRADO Y RANKING =====

def filtrar_destinos_por_preferencias(preferencias):
    """
    Función pura: filtra destinos según preferencias básicas
    Usa map y filter
    """
    # Filter: obtener destinos que cumplen con presupuesto
    destinos_presupuesto = list(filter(
        lambda d: preferencias.get('presupuesto') in d['budget_level'],
        DESTINATIONS
    ))
    
    # Filter: obtener destinos que cumplen con clima
    destinos_clima = list(filter(
        lambda d: d['climate'] == preferencias.get('clima'),
        destinos_presupuesto
    ))
    
    return destinos_clima if destinos_clima else destinos_presupuesto

def ranking_destinos(preferencias):
    """
    Función pura: ranking de todos los destinos según puntuación
    Usa map para calcular puntuaciones y sorted para ordenar
    """
    # Map: calcular puntuación para cada destino
    destinos_puntuados = list(map(
        lambda d: {
            **d,
            'scoring': calcular_puntuacion_destino(d, preferencias)
        },
        DESTINATIONS
    ))
    
    # Sorted: ordenar por puntuación descendente
    return sorted(
        destinos_puntuados,
        key=lambda d: d['scoring']['porcentaje'],
        reverse=True
    )

def obtener_recomendacion_principal(preferencias):
    """
    Función pura: obtiene el destino mejor puntuado
    """
    ranking = ranking_destinos(preferencias)
    return ranking[0] if ranking else None

def obtener_alternativas(preferencias, cantidad=3, excluir_principal=True):
    """
    Función pura: obtiene alternativas de destinos
    """
    ranking = ranking_destinos(preferencias)
    
    if excluir_principal and ranking:
        ranking = ranking[1:]
    
    # Map: extraer solo los primeros N destinos
    return list(map(
        lambda d: {
            'name': d['name'],
            'country': d['country'],
            'image': d['image'],
            'porcentaje': d['scoring']['porcentaje']
        },
        ranking[:cantidad]
    ))

# ===== VALIDACIONES =====

def validar_preferencias(preferencias):
    """
    Función pura: valida que las preferencias sean válidas
    """
    presupuestos_validos = ['economico', 'moderado', 'premium']
    climas_validos = ['calido', 'templado', 'frio']
    grupos_validos = ['solo', 'pareja', 'amigos', 'familia']
    tipos_viaje_validos = ['cultural', 'aventura', 'playa', 'naturaleza', 'gastronomico', 'relax']
    validaciones = {
        'presupuesto': preferencias.get('presupuesto') in presupuestos_validos,
        'clima': preferencias.get('clima') in climas_validos,
        'duracion': 1 <= preferencias.get('duracion', 7) <= 15,
        'grupo': preferencias.get('grupo') in grupos_validos,
        'tipo_viaje': preferencias.get('tipo_viaje') in tipos_viaje_validos,
    }
    
    # Reduce: verificar que todas las validaciones pasen
    todas_validas = reduce(
        lambda acc, valid: acc and valid,
        validaciones.values(),
        True
    )
    
    return {'validas': todas_validas, 'detalles': validaciones}
