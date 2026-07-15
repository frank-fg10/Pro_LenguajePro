# Paradigma Lógico - Motor de Inferencia con pyDatalog
"""
Este módulo implementa el paradigma lógico usando pyDatalog.

En vez de usar condicionales imperativos (if/else), se define:
  1. Una BASE DE HECHOS (facts) generada a partir de DESTINATIONS.
  2. REGLAS lógicas (rules) que combinan esos hechos mediante conjunción.
  3. CONSULTAS (queries) que el motor resuelve por inferencia/unificación.

Esto reemplaza al enfoque anterior (funciones puras con if) por un
verdadero motor de reglas declarativo, tal como pide la consigna del
curso (pyDatalog / kanren u otra librería lógica).
"""

import threading

from pyDatalog import pyDatalog
from models.data import DESTINATIONS

# ===== TÉRMINOS LÓGICOS (variables y predicados) =====
pyDatalog.create_terms(
    'compatible_presupuesto, compatible_tipo_viaje, compatible_clima, '
    'compatible_actividad, compatible_grupo, '
    'duracion_min, duracion_max, compatible_duracion, '
    'recomendacion_fuerte, '
    'D, P, T, C, A, G, Dias_, Min_, Max_'
)

# pyDatalog mantiene un motor de inferencia y una base de hechos
# INDEPENDIENTE por cada hilo (thread-local). Flask/Werkzeug puede atender
# cada request en un hilo distinto al que importó este módulo, así que no
# basta con cargar los hechos una sola vez de forma global: hay que
# garantizar que CADA hilo tenga su propio motor inicializado con sus
# propios hechos/reglas. Por eso usamos threading.local() en vez de un
# simple booleano global.
_estado_hilo = threading.local()


def _cargar_base_de_hechos():
    """
    Carga la base de conocimiento (hechos) en el motor pyDatalog a partir
    de DESTINATIONS, y define las reglas de inferencia.
    Se ejecuta una sola vez POR HILO (la primera vez que ese hilo la necesita).
    """
    if getattr(_estado_hilo, 'listo', False):
        return

    # pyDatalog.clear() inicializa/reinicia el motor lógico del hilo actual.
    # Es necesario porque cada hilo empieza con su propio motor vacío.
    pyDatalog.clear()

    # ----- HECHOS: uno por cada relación destino-atributo -----
    for d in DESTINATIONS:
        nombre = d['name']

        for b in d['budget_level']:
            +compatible_presupuesto(nombre, b)

        for t in d['trip_types']:
            +compatible_tipo_viaje(nombre, t)

        +compatible_clima(nombre, d['climate'])

        for act in d['activities']:
            +compatible_actividad(nombre, act)

        for g in d['group_types']:
            +compatible_grupo(nombre, g)

        +duracion_min(nombre, d['ideal_duration_min'])
        +duracion_max(nombre, d['ideal_duration_max'])

    # ----- REGLA 1: compatibilidad de duración por rango -----
    # compatible_duracion(destino, dias) es verdadero si dias cae dentro
    # del rango [duracion_min, duracion_max] del destino.
    compatible_duracion(D, Dias_) <= (
        duracion_min(D, Min_) &
        duracion_max(D, Max_) &
        (Min_ <= Dias_) &
        (Dias_ <= Max_)
    )

    # ----- REGLA 2 (compuesta): inferencia de "recomendación fuerte" -----
    # Un destino se infiere como fuertemente recomendado cuando se cumplen
    # simultáneamente presupuesto + clima + tipo de viaje. Esta regla
    # combina tres hechos independientes mediante conjunción lógica,
    # derivando un nuevo hecho que no estaba almacenado explícitamente.
    recomendacion_fuerte(D, P, C, T) <= (
        compatible_presupuesto(D, P) &
        compatible_clima(D, C) &
        compatible_tipo_viaje(D, T)
    )

    _estado_hilo.listo = True


# ===== CONSULTAS (queries) - una por cada regla individual =====

def es_compatible_presupuesto(destino_nombre, presupuesto_usuario):
    """Consulta lógica: ¿el destino admite este nivel de presupuesto?"""
    _cargar_base_de_hechos()
    return bool(compatible_presupuesto(destino_nombre, presupuesto_usuario))


def es_compatible_tipo_viaje(destino_nombre, tipo_viaje):
    """Consulta lógica: ¿el destino ofrece este tipo de viaje?"""
    _cargar_base_de_hechos()
    return bool(compatible_tipo_viaje(destino_nombre, tipo_viaje))


def es_compatible_clima(destino_nombre, clima_preferido):
    """Consulta lógica: ¿el clima del destino coincide con la preferencia?"""
    _cargar_base_de_hechos()
    return bool(compatible_clima(destino_nombre, clima_preferido))


def es_compatible_duracion(destino_nombre, dias_viaje):
    """Consulta lógica (usa la regla de rango): ¿la duración es adecuada?"""
    _cargar_base_de_hechos()
    return bool(compatible_duracion(destino_nombre, dias_viaje))


def es_compatible_actividad(destino_nombre, actividad_usuario):
    """Consulta lógica: ¿el destino ofrece esta actividad?"""
    _cargar_base_de_hechos()
    return bool(compatible_actividad(destino_nombre, actividad_usuario))


def es_compatible_grupo(destino_nombre, tipo_grupo):
    """Consulta lógica: ¿el destino es adecuado para este tipo de grupo?"""
    _cargar_base_de_hechos()
    return bool(compatible_grupo(destino_nombre, tipo_grupo))


def es_recomendacion_fuerte(destino_nombre, presupuesto, clima, tipo_viaje):
    """
    Consulta la REGLA COMPUESTA: True si el destino cumple a la vez
    presupuesto + clima + tipo de viaje. Es inferencia lógica real,
    no un simple lookup de hechos.
    Disponible para usos futuros (ej. un endpoint de "recomendaciones
    fuertes" o estadísticas), sin afectar el flujo actual.
    """
    _cargar_base_de_hechos()
    return bool(recomendacion_fuerte(destino_nombre, presupuesto, clima, tipo_viaje))


# ===== REGLA COMPUESTA GENERAL (usada por controller.py) =====

def verificar_compatibilidad_logica(destino_nombre, preferencias):
    """
    Aplica todas las reglas lógicas (vía pyDatalog) para determinar la
    compatibilidad de un destino con las preferencias del usuario.
    Cada valor del diccionario proviene de una consulta al motor de
    inferencia (unificación de hechos y reglas), no de condicionales
    imperativos como en la versión anterior.
    Mantiene la misma firma y forma de retorno que antes, así que
    controller.py y processor.py no necesitan cambios.
    """
    _cargar_base_de_hechos()

    actividad = preferencias.get('actividades', [''])[0] if preferencias.get('actividades') else ''

    compatibilidad = {
        'presupuesto': es_compatible_presupuesto(destino_nombre, preferencias.get('presupuesto')),
        'tipo_viaje': es_compatible_tipo_viaje(destino_nombre, preferencias.get('tipo_viaje')),
        'clima': es_compatible_clima(destino_nombre, preferencias.get('clima')),
        'duracion': es_compatible_duracion(destino_nombre, preferencias.get('duracion', 7)),
        'actividad': es_compatible_actividad(destino_nombre, actividad) if actividad else False,
        'grupo': es_compatible_grupo(destino_nombre, preferencias.get('grupo')),
    }
    return compatibilidad


def contar_compatibilidades(resultado_reglas):
    """Cuenta cuántas reglas lógicas se cumplen."""
    return sum(1 for v in resultado_reglas.values() if v)