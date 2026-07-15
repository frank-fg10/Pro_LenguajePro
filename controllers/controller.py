# Paradigma Imperativo/OO - Controlador Principal
from models.processor import (
    obtener_recomendacion_principal,
    obtener_alternativas,
    validar_preferencias,
    ranking_destinos
)
from models.logic_rules import verificar_compatibilidad_logica, contar_compatibilidades
from models.data import DESTINATIONS

class TravelRecommendationController:
    """
    Controlador principal del sistema de recomendaciones
    Maneja el flujo de la aplicación y eventos del usuario
    """
    
    def __init__(self):
        self.preferencias_actuales = {}
        self.recomendacion_actual = None
        self.alternativas = []
        self.historial = []
    
    def procesar_preferencias(self, datos_formulario):
        """
        Procesa los datos del formulario del usuario
        Valida, normaliza y guarda las preferencias
        """
        def obtener_actividades(datos):
            if hasattr(datos, 'getlist'):
                return datos.getlist('actividades')

            actividades = datos.get('actividades', [])
            if isinstance(actividades, list):
                return actividades
            if actividades:
                return [actividades]
            return []

        presupuesto_map = {
            'bajo': 'economico',
            'medio': 'moderado',
            'alto': 'premium',
        }
        duracion_map = {
            'corta': 2,
            'media': 5,
            'larga': 10,
            'extensa': 15,
        }
        actividad_map = {
            'senderismo': 'montana',
            'natacion': 'playa',
            'fotografia': 'naturaleza',
            'vida_nocturna': 'aventura',
        }

        duracion_raw = datos_formulario.get('duracion') or 7
        duracion = duracion_map.get(duracion_raw, duracion_raw)
        try:
            duracion = int(duracion)
        except (TypeError, ValueError):
            return {
                'success': False,
                'error': 'Preferencias inválidas',
                'detalles': {'duracion': False}
            }

        actividades = [
            actividad_map.get(actividad, actividad)
            for actividad in obtener_actividades(datos_formulario)
        ]

        preferencias = {
            'presupuesto': presupuesto_map.get(datos_formulario.get('presupuesto'), datos_formulario.get('presupuesto')),
            'duracion': duracion,
            'tipo_viaje': datos_formulario.get('tipo_viaje'),
            'clima': 'frio' if datos_formulario.get('clima') == 'muy_frio' else datos_formulario.get('clima'),
            'grupo': datos_formulario.get('grupo'),
            'genero': datos_formulario.get('genero'),
            'actividades': actividades,
        }
        
        # Validar preferencias
        validacion = validar_preferencias(preferencias)
        if not validacion['validas']:
            return {
                'success': False,
                'error': 'Preferencias inválidas',
                'detalles': validacion['detalles']
            }
        
        self.preferencias_actuales = preferencias
        return {'success': True, 'preferencias': preferencias}
    
    def generar_recomendacion(self):
        """
        Genera la recomendación principal y alternativas
        """
        if not self.preferencias_actuales:
            return {
                'success': False,
                'error': 'No hay preferencias cargadas'
            }
        
        # Obtener recomendación principal
        recomendacion = obtener_recomendacion_principal(self.preferencias_actuales)
        
        if not recomendacion:
            return {
                'success': False,
                'error': 'No se pudo generar recomendación'
            }
        
        # Verificar compatibilidad lógica
        compatibilidad_logica = verificar_compatibilidad_logica(
            recomendacion['name'],
            self.preferencias_actuales
        )
        coincidencias = contar_compatibilidades(compatibilidad_logica)
        
        # Enriquecer la recomendación con datos lógicos
        self.recomendacion_actual = {
            **recomendacion,
            'compatibilidad_logica': compatibilidad_logica,
            'coincidencias': coincidencias,
            'puntuacion_final': recomendacion['scoring']['porcentaje']
        }
        
        # Obtener alternativas
        self.alternativas = obtener_alternativas(self.preferencias_actuales, cantidad=3)
        
        # Guardar en historial
        self.historial.append({
            'preferencias': self.preferencias_actuales.copy(),
            'recomendacion': recomendacion['name'],
            'puntuacion': recomendacion['scoring']['porcentaje']
        })
        
        return {
            'success': True,
            'recomendacion': self.recomendacion_actual,
            'alternativas': self.alternativas
        }
    
    def obtener_detalles_recomendacion(self):
        """
        Retorna los detalles completos de la recomendación actual
        """
        if not self.recomendacion_actual:
            return {
                'success': False,
                'error': 'No hay recomendación disponible'
            }
        
        destino = self.recomendacion_actual
        
        # Generar razones de compatibilidad
        razones = self._generar_razones_compatibilidad(destino)
        
        return {
            'success': True,
            'destino': {
                'id': destino['id'],
                'name': destino['name'],
                'country': destino['country'],
                'description': destino['description'],
                'image': destino['image'],
                'puntuacion': destino['puntuacion_final'],
                'compatibilidad_logica': destino['compatibilidad_logica'],
                'coincidencias_logicas': destino['coincidencias'],
                'highlights': destino['highlights'],
                'razones': razones,
                'trip_types': destino['trip_types'],
                'activities': destino['activities'],
                'climate': destino['climate'],
            },
            'alternativas': self.alternativas
        }
    
    def _generar_razones_compatibilidad(self, destino):
        """
        Genera lista de razones por las cuales el destino es recomendado
        """
        razones = []
        prefs = self.preferencias_actuales
        scoring = destino['scoring']['detalles']
        
        # Razón 1: Compatibilidad de presupuesto
        if scoring['presupuesto'] > 20:
            razones.append(f"Compatible con tu presupuesto {prefs['presupuesto']}")
        
        # Razón 2: Clima
        if scoring['clima'] == 20:
            razones.append(f"Coincide con tu clima preferido: {prefs['clima']}")
        
        # Razón 3: Duración
        if scoring['duracion'] > 25:
            razones.append(f"Ideal para el número de días indicado ({prefs['duracion']} días)")
        
        # Razón 4: Tipo de viaje
        if scoring['tipo_viaje'] > 15:
            razones.append(f"Se adapta a tu tipo de viaje: {prefs['tipo_viaje']}")
        
        # Razón 5: Grupo
        if scoring['grupo'] > 10:
            razones.append(f"Perfecto para viajar {prefs['grupo']}")
        
        # Razón 6: Actividades
        if scoring['actividades'] > 10:
            razones.append(f"Ofrece las actividades que buscas")
        
        return razones
    
    def resetear_sistema(self):
        """
        Reinicia el sistema para una nueva búsqueda
        """
        self.preferencias_actuales = {}
        self.recomendacion_actual = None
        self.alternativas = []
        return {'success': True, 'mensaje': 'Sistema reiniciado'}
    
    def obtener_estadisticas(self):
        """
        Retorna estadísticas del sistema
        """
        return {
            'total_destinos': len(DESTINATIONS),
            'total_recomendaciones_generadas': len(self.historial),
            'destinos_mas_recomendados': self._destinos_mas_recomendados(),
            'presupuestos_comunes': self._presupuestos_comunes()
        }
    
    def _destinos_mas_recomendados(self):
        """
        Retorna los destinos más recomendados del historial
        """
        if not self.historial:
            return []
        
        conteos = {}
        for item in self.historial:
            nombre = item['recomendacion']
            conteos[nombre] = conteos.get(nombre, 0) + 1
        
        # Ordenar por frecuencia
        return sorted(conteos.items(), key=lambda x: x[1], reverse=True)[:5]
    
    def _presupuestos_comunes(self):
        """
        Retorna los presupuestos más consultados
        """
        if not self.historial:
            return {}
        
        conteos = {}
        for item in self.historial:
            presup = item['preferencias']['presupuesto']
            conteos[presup] = conteos.get(presup, 0) + 1
        
        return conteos

# Instancia global del controlador
controller = TravelRecommendationController()
