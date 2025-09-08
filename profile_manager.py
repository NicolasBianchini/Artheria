# profile_manager.py
import json
import os

class Profile:
    def __init__(self, name):
        self.name = name
        self.is_calibrated = True  # Sempre calibrado com sopro mágico
        self.calibration_data = {
            'max_breath_rms': 1.0,
            'magic_breath_power': 1.0,  # Poder do sopro mágico
            'auto_calibrated': True
        }
        self.progress = {
            'worlds_unlocked': ['boat_scene', 'video_car_scene', 'rock_band_scene'],
            'achievements': ['sopro_magico_desbloqueado']
        }

    def save(self):
        profile_path = f"profile_{self.name}.json"
        with open(profile_path, "w") as f:
            json.dump(self.__dict__, f, indent=4)
        print(f"Perfil '{self.name}' salvo.")

    @staticmethod
    def load(name):
        profile_path = f"profile_{name}.json"
        if not os.path.exists(profile_path):
            return None
        try:
            with open(profile_path, "r") as f:
                data = json.load(f)
                profile = Profile(name)
                profile.__dict__.update(data)
                print(f"Perfil '{name}' carregado.")
                return profile
        except (json.JSONDecodeError, KeyError):
            print(f"Erro ao carregar o perfil '{name}'. Arquivo corrompido.")
            return None

class ProfileManager:
    def __init__(self):
        self.current_profile = None

    def create_profile(self, name):
        if not name.isalnum(): # Nomes simples para evitar problemas com nome de arquivo
            print("Nome de perfil inválido. Use apenas letras e números.")
            return False
        self.current_profile = Profile(name)
        self.current_profile.save()
        return True

    def load_profile(self, name):
        profile = Profile.load(name)
        if profile:
            self.current_profile = profile
            return True
        return False

    def get_current_profile(self):
        return self.current_profile
    
    def auto_calibrate_magic_breath(self, input_manager):
        """Calibração automática do sopro mágico"""
        if self.current_profile:
            # Obtém algumas amostras do sopro para calibrar automaticamente
            samples = []
            for _ in range(30):  # 30 amostras
                breath = input_manager.get_breath_intensity()
                if breath > 0:
                    samples.append(breath)
            
            if samples:
                # Calcula o poder mágico baseado nas amostras
                avg_breath = sum(samples) / len(samples)
                max_breath = max(samples)
                
                # Define o poder do sopro mágico
                magic_power = max(1.0, max_breath * 1.5)  # Pelo menos 1.0, idealmente 1.5x o máximo
                
                self.current_profile.calibration_data['max_breath_rms'] = magic_power
                self.current_profile.calibration_data['magic_breath_power'] = magic_power
                self.current_profile.calibration_data['auto_calibrated'] = True
                self.current_profile.is_calibrated = True
                
                print(f"🌟 Sopro Mágico calibrado! Poder: {magic_power:.2f}")
                return True
        
        return False