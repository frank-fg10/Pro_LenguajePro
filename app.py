from flask import Flask, render_template, request, jsonify, redirect
from controllers.controller import controller
import json

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# ===== RUTAS =====

@app.route('/')
def index():
    """Página principal - Landing"""
    return render_template('Index.html')

@app.route('/formulario')
def formulario():
    """Página del formulario de preferencias"""
    return render_template('Formulario.html')

@app.route('/recomendacion', methods=['GET', 'POST'])
def recomendacion():
    if request.method == 'POST':
        resultado = controller.procesar_preferencias(request.form)
        if resultado['success']:
            recomendacion_generada = controller.generar_recomendacion()
            if recomendacion_generada['success']:
                return redirect('/recomendacion')

        return render_template('Formulario.html'), 400

    """Página de recomendación"""
    return render_template('Recomendacion.html')

@app.route('/about')
def about():
    """Página sobre el sistema"""
    return render_template('About.html')

# ===== API ENDPOINTS =====

@app.route('/api/procesar-preferencias', methods=['POST'])
def procesar_preferencias():
    """
    Endpoint para procesar las preferencias del usuario
    Recibe datos del formulario y los valida
    """
    try:
        datos = request.get_json()
        
        # Procesar preferencias a través del controlador
        resultado = controller.procesar_preferencias(datos)
        
        if resultado['success']:
            return jsonify({
                'success': True,
                'mensaje': 'Preferencias procesadas correctamente',
                'preferencias': resultado['preferencias']
            })
        else:
            return jsonify({
                'success': False,
                'error': resultado['error'],
                'detalles': resultado.get('detalles')
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al procesar preferencias: {str(e)}'
        }), 500

@app.route('/api/generar-recomendacion', methods=['POST'])
def generar_recomendacion():
    """
    Endpoint para generar la recomendación
    Procesa las preferencias almacenadas y retorna el destino recomendado
    """
    try:
        resultado = controller.generar_recomendacion()
        
        if resultado['success']:
            return jsonify({
                'success': True,
                'recomendacion': resultado['recomendacion'],
                'alternativas': resultado['alternativas'],
                'mensaje': 'Recomendación generada exitosamente'
            })
        else:
            return jsonify({
                'success': False,
                'error': resultado['error']
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al generar recomendación: {str(e)}'
        }), 500

@app.route('/api/detalles-recomendacion', methods=['GET'])
def detalles_recomendacion():
    """
    Endpoint para obtener detalles completos de la recomendación
    """
    try:
        resultado = controller.obtener_detalles_recomendacion()
        
        if resultado['success']:
            return jsonify(resultado)
        else:
            return jsonify(resultado), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al obtener detalles: {str(e)}'
        }), 500

@app.route('/api/nueva-busqueda', methods=['POST'])
def nueva_busqueda():
    """
    Endpoint para reiniciar el sistema y hacer una nueva búsqueda
    """
    try:
        resultado = controller.resetear_sistema()
        return jsonify(resultado)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al reiniciar: {str(e)}'
        }), 500

@app.route('/api/estadisticas', methods=['GET'])
def estadisticas():
    """
    Endpoint para obtener estadísticas del sistema
    """
    try:
        stats = controller.obtener_estadisticas()
        return jsonify({
            'success': True,
            'estadisticas': stats
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al obtener estadísticas: {str(e)}'
        }), 500

# ===== MANEJO DE ERRORES =====

@app.errorhandler(404)
def no_encontrado(error):
    return jsonify({
        'success': False,
        'error': 'Página no encontrada'
    }), 404

@app.errorhandler(500)
def error_servidor(error):
    return jsonify({
        'success': False,
        'error': 'Error interno del servidor'
    }), 500

# ===== EJECUCIÓN =====

if __name__ == '__main__':
    print("🚀 Iniciando TravelSmart...")
    print("📍 Abre: http://localhost:5000")
    app.run(debug=True, port=5000)
