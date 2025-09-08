# scenes/video_car_scene.py
import pygame
from scenes.base_scene import BaseScene
import settings
import cv2
import numpy as np

class VideoCarScene(BaseScene):
    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.input_manager = self.scene_manager.input_manager
        self.profile = self.scene_manager.profile_manager.get_current_profile()
        
        if not self.profile:
            self.scene_manager.go_to_scene('WorldMapScene')
            return

        # Carregar o vídeo do carro
        self.video_path = 'assets/images/video_carro.mp4'
        self.video_capture = cv2.VideoCapture(self.video_path)
        self.current_video_frame_index = 0
        self.playback_speed_multiplier = 0.2
        
        if not self.video_capture.isOpened():
            print(f"Erro ao abrir o vídeo: {self.video_path}")
            self.video_capture = None
        else:
            self.total_video_frames = int(self.video_capture.get(cv2.CAP_PROP_FRAME_COUNT))
            self.video_fps = int(self.video_capture.get(cv2.CAP_PROP_FPS))
            self.video_width = int(self.video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.video_height = int(self.video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"Vídeo carregado: {self.video_path}, Frames: {self.total_video_frames}, FPS: {self.video_fps}")

        # Controle de velocidade
        self.rewind_base_speed = 0.5

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.scene_manager.go_to_scene('WorldMapScene')

    def update(self):
        breath = self.input_manager.get_breath_intensity()
        
        # Normaliza o esforço baseado na intensidade do sopro
        self.normalized_effort = min(1.0, breath * 2.0)
        
        # Controla a reprodução do vídeo baseado no sopro
        if self.normalized_effort > 0.15: 
            # Acelera o vídeo quando assopra
            self.playback_speed_multiplier = min(3.0, self.playback_speed_multiplier + 0.05)
            self.current_video_frame_index += int(self.playback_speed_multiplier * 1) 
        else: 
            # Retrocede o vídeo quando não assopra
            self.playback_speed_multiplier = max(0.05, self.playback_speed_multiplier - 0.05)
            self.current_video_frame_index -= int(self.playback_speed_multiplier * self.rewind_base_speed)
        
        # Mantém o frame dentro dos limites do vídeo
        self.current_video_frame_index = max(0, min(self.current_video_frame_index, self.total_video_frames - 1))

    def draw(self, screen):
        if self.video_capture and self.current_video_frame_index < self.total_video_frames:
            try:
                self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, self.current_video_frame_index)
                ret, frame = self.video_capture.read()
                
                if ret and frame is not None:
                    # Converte de BGR para RGB
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    # Transpõe o array para o formato correto do pygame
                    frame = np.transpose(frame, (1, 0, 2))
                    
                    # Converte para superfície do pygame
                    frame_surface = pygame.surfarray.make_surface(frame)

                    # Redimensiona para a tela
                    if frame_surface.get_width() != settings.SCREEN_WIDTH or frame_surface.get_height() != settings.SCREEN_HEIGHT:
                        frame_surface = pygame.transform.smoothscale(frame_surface, (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))

                    screen.blit(frame_surface, (0, 0))
                    
                    # Desenha informações de controle
                    self._draw_control_info(screen)
                else:
                    print(f"Erro ao ler o frame {self.current_video_frame_index}")
                    screen.fill(settings.BLACK)
            except Exception as e:
                print(f"Erro ao processar frame: {e}")
                screen.fill(settings.BLACK)
        else:
            screen.fill(settings.BLACK)
    
    def _draw_control_info(self, screen):
        """Desenha informações de controle do vídeo"""
        font = pygame.font.Font(settings.FONT_PATH, 24)
        
        # Barra de controle de respiração
        bar_width = 400
        bar_height = 30
        bar_x = 20
        bar_y = 20
        
        # Fundo da barra
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height), border_radius=15)
        pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height), 2, border_radius=15)
        
        # Preenche a barra baseado no esforço
        if hasattr(self, 'normalized_effort') and self.normalized_effort > 0:
            fill_width = min(self.normalized_effort * bar_width, bar_width)
            fill_rect = pygame.Rect(bar_x, bar_y, fill_width, bar_height)
            
            # Cor baseada na intensidade
            if self.normalized_effort > 0.7:
                color = (255, 100, 100)  # Vermelho para sopro forte
            elif self.normalized_effort > 0.4:
                color = (255, 200, 100)  # Laranja para sopro médio
            else:
                color = (100, 255, 100)  # Verde para sopro suave
            
            pygame.draw.rect(screen, color, fill_rect, border_radius=15)
        
        # Texto da barra
        breath_text = f"Respiração: {int(self.normalized_effort * 100) if hasattr(self, 'normalized_effort') else 0}%"
        text_surf = font.render(breath_text, True, (255, 255, 255))
        screen.blit(text_surf, (bar_x, bar_y + bar_height + 10))
        
        # Instruções
        instructions = [
            "Assopre para acelerar o vídeo",
            "Pare de assoprar para retroceder",
            "ESC - Voltar ao mapa"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_surf = font.render(instruction, True, (255, 255, 255))
            screen.blit(inst_surf, (20, settings.SCREEN_HEIGHT - 100 + i * 30))