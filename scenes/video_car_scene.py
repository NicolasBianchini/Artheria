# scenes/boat_scene.py
import pygame
from scenes.base_scene import BaseScene
import settings
import math
import random
import cv2 # Importar OpenCV
import numpy as np # Importar NumPy para manipulação de arrays

class VideoCarScene(BaseScene):
    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.input_manager = self.scene_manager.input_manager

        self.current_video_frame_index = 0
        self.playback_speed_multiplier = 0.2 # Multiplicador inicial menor para suavizar o "arranque"

        self.profile = self.scene_manager.profile_manager.get_current_profile()
        
        if not self.profile or not self.profile.is_calibrated:
            self.scene_manager.go_to_scene('LoginScene')
            return

        # Removido: self.max_calibrated_breath = self.profile.calibration_data.get('max_breath_rms', 1.0)
        
        # Carregar o vídeo do carro
        self.video_path = 'assets/images/video_carro.mp4'
        self.video_capture = cv2.VideoCapture(self.video_path)
        self.total_video_frames = 1 # Inicialização padrão
        self.video_fps = 240 # Inicialização padrão
        
        if not self.video_capture.isOpened():
            print(f"Erro ao abrir o vídeo: {self.video_path}")
            self.video_capture = None
        else:
            # Garantir que o video_fps seja 240 para a lógica do jogo
            self.total_video_frames = int(self.video_capture.get(cv2.CAP_PROP_FRAME_COUNT))
            print(f"FPS NATIVO DO VÍDEO: {self.video_capture.get(cv2.CAP_PROP_FPS)}") # Temporário para depuração
            self.video_fps = 240 # Força o FPS para 240
            self.video_width = int(self.video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.video_height = int(self.video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"Vídeo carregado: {self.video_path}, Frames: {self.total_video_frames}, FPS: {self.video_fps}")

        # Nova variável para controlar a velocidade base de retrocesso
        self.rewind_base_speed = 0.5 
        
        self.boat_pos_x = 0 
        self.boat_pos_y = 0 
        self.finish_line_x = settings.SCREEN_WIDTH 
        
        self.min_y = 0 
        self.max_y = settings.SCREEN_HEIGHT

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.scene_manager.go_to_scene('WorldMapScene')

    def update(self):
        breath = self.input_manager.get_breath_intensity()
        
        # Normaliza o esforço baseado na intensidade do sopro
        # Um multiplicador de 0.5 significa que uma intensidade de sopro de 0.5 será 100% de esforço
        self.normalized_effort = min(1.0, breath * 2.0) # Escala o sopro para 0-1, limite em 1.0
        
        # Ajuste para suavizar a aceleração e garantir retrocesso
        if self.normalized_effort > 0.15: 
            # Acelera mais gradualmente com um máximo
            self.playback_speed_multiplier = min(3.0, self.playback_speed_multiplier + 0.05) # Limite máximo de aceleração e incremento menor
            self.current_video_frame_index += int(self.playback_speed_multiplier * 1) 
        else: 
            # Retrocede o vídeo, garantindo que o multiplicador não zere e que sempre haja um retrocesso mínimo
            self.playback_speed_multiplier = max(0.05, self.playback_speed_multiplier - 0.05) # Limite mínimo para retrocesso contínuo
            self.current_video_frame_index -= int(self.playback_speed_multiplier * self.rewind_base_speed) # Retrocede de forma mais notável e contínua
        
        self.current_video_frame_index = max(0, min(self.current_video_frame_index, self.total_video_frames - 1))

    def draw(self, screen):
        if self.video_capture and self.current_video_frame_index < self.total_video_frames:
            self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, self.current_video_frame_index)
            ret, frame = self.video_capture.read()
            
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = np.rot90(frame, k=-1) # Rotaciona 90 graus no sentido horário
                frame = cv2.flip(frame, 1) # Espelha o frame horizontalmente
                frame = pygame.surfarray.make_surface(frame)

                # Redimensiona apenas se necessário e com smoothscale para melhor qualidade
                if frame.get_width() != settings.SCREEN_WIDTH or frame.get_height() != settings.SCREEN_HEIGHT:
                    frame = pygame.transform.smoothscale(frame, (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))

                screen.blit(frame, (0, 0))
            else:
                print(f"Erro ao ler o frame {self.current_video_frame_index}")
                screen.fill(settings.BLACK)
        else:
            screen.fill(settings.BLACK)