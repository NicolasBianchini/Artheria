# app.py - Flask Web Application
from flask import Flask, render_template, jsonify, request
import json
import os
from input_manager import InputManager
from profile_manager import ProfileManager

app = Flask(__name__)

# Inicializa os gerenciadores
input_manager = InputManager()
profile_manager = ProfileManager()

# Inicia o input manager
input_manager.start()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/boat-game')
def boat_game():
    return render_template('boat_game.html')

@app.route('/balloon-game')
def balloon_game():
    return render_template('balloon_game.html')

@app.route('/api/breath-intensity')
def get_breath_intensity():
    """API para obter intensidade do sopro"""
    intensity = input_manager.get_breath_intensity()
    return jsonify({'intensity': intensity})

@app.route('/api/motion-detected')
def get_motion_detected():
    """API para detectar movimento"""
    motion = input_manager.get_motion_detected()
    intensity = input_manager.get_motion_intensity()
    return jsonify({
        'motion_detected': motion,
        'intensity': intensity
    })

@app.route('/api/calibrate', methods=['POST'])
def calibrate():
    """API para calibrar o microfone"""
    data = request.json
    multiplier = data.get('multiplier', 1.0)
    input_manager.set_breath_multiplier(multiplier)
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    # Cria perfil padrão se não existir
    if not profile_manager.current_profile:
        profile_manager.create_profile("Guardião")
    
    print("🌟 Iniciando Aetheria Web...")
    print("💨 Sopro Mágico ativado!")
    print("🌐 Acesse: http://localhost:8080")
    
    app.run(debug=True, host='0.0.0.0', port=8080)
