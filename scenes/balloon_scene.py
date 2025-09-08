# scenes/balloon_scene.py
import pygame
import math
import random
import time
import cv2
import numpy as np
from scenes.base_scene import BaseScene
import settings

class BalloonScene(BaseScene):
    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.input_manager = self.scene_manager.input_manager
        self.profile = self.scene_manager.profile_manager.get_current_profile()
        
        if not self.profile:
            self.scene_manager.go_to_scene('WorldMapScene')
            return

        # Configurações da cena
        self.font = pygame.font.Font(settings.FONT_PATH, 32)
        self.small_font = pygame.font.Font(settings.FONT_PATH, 20)
        self.title_font = pygame.font.Font(settings.FONT_PATH, 48)
        
        # Sistema do balão
        self.balloon = {
            "x": settings.SCREEN_WIDTH // 2,
            "y": settings.SCREEN_HEIGHT // 2,
            "base_radius": 30,
            "current_radius": 30,
            "max_radius": 200,
            "color": (255, 100, 100),  # Vermelho inicial
            "fill_level": 0.0,  # 0.0 a 1.0
            "is_blowing": False,
            "blow_start_time": 0,
            "deflate_speed": 0.5,  # Velocidade de esvaziamento
            "blow_particles": [],
            "float_offset": 0.0,  # Para animação de flutuação
            "float_speed": 2.0,  # Velocidade da flutuação
            "sway_offset": 0.0,  # Para movimento lateral
            "sway_speed": 1.5,  # Velocidade do balanço
            "pulse_scale": 1.0,  # Para efeito de pulsação
            "pulse_speed": 3.0  # Velocidade da pulsação
        }
        
        # Sistema de pontuação
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.perfect_blows = 0
        self.total_blows = 0
        
        # Sistema de níveis
        self.level = 1
        self.target_size = 80  # Tamanho alvo para completar o nível
        self.level_completed = False
        self.level_start_time = time.time()
        
        # Configurações de sopro
        self.breath_threshold = 0.1  # Threshold mínimo para detectar sopro
        self.breath_sensitivity = 2.0  # Sensibilidade do sopro
        self.max_blow_duration = 5.0  # Duração máxima de sopro contínuo
        
        # Efeitos visuais
        self.background_particles = []
        self.explosion_effects = []
        self._generate_background_particles()
        
        # Sistema de feedback
        self.feedback_messages = []
        self.feedback_timer = 0
        
        # Configurações da câmera
        self.camera_frame = None
        self.show_camera = True
        
        # Sistema de calibração
        self.calibration_mode = False
        self.calibration_samples = []
        self.calibration_complete = False
        
    def _generate_background_particles(self):
        """Gera partículas de fundo para criar atmosfera"""
        for _ in range(30):
            particle = {
                'x': random.randint(0, settings.SCREEN_WIDTH),
                'y': random.randint(0, settings.SCREEN_HEIGHT),
                'size': random.randint(2, 5),
                'speed': random.uniform(0.3, 1.0),
                'color': random.choice([
                    (255, 200, 200),  # Rosa claro
                    (200, 255, 200),  # Verde claro
                    (200, 200, 255),  # Azul claro
                    (255, 255, 200)   # Amarelo claro
                ]),
                'direction': random.uniform(0, 2 * math.pi),
                'life': random.uniform(2.0, 5.0),
                'max_life': random.uniform(2.0, 5.0)
            }
            self.background_particles.append(particle)
    
    def _detect_breath(self):
        """Detecta e processa o sopro do usuário"""
        breath_intensity = self.input_manager.get_breath_intensity()
        current_time = time.time()
        
        # Detecta se está soprando
        is_blowing = breath_intensity > self.breath_threshold
        
        if is_blowing and not self.balloon["is_blowing"]:
            # Início do sopro
            self.balloon["is_blowing"] = True
            self.balloon["blow_start_time"] = current_time
            self.total_blows += 1
            
        elif not is_blowing and self.balloon["is_blowing"]:
            # Fim do sopro
            self.balloon["is_blowing"] = False
            self._end_blow()
            
        elif self.balloon["is_blowing"]:
            # Soprando continuamente
            blow_duration = current_time - self.balloon["blow_start_time"]
            
            # Verifica se excedeu o tempo máximo
            if blow_duration > self.max_blow_duration:
                self.balloon["is_blowing"] = False
                self._end_blow()
                self._add_feedback("Muito tempo soprando!", (255, 100, 100))
                return
            
            # Calcula intensidade do sopro (0.0 a 1.0)
            breath_strength = min(1.0, breath_intensity * self.breath_sensitivity)
            
            # Enche o balão baseado na intensidade
            self._inflate_balloon(breath_strength)
            
            # Cria partículas de sopro
            self._create_blow_particles(breath_strength)
    
    def _inflate_balloon(self, intensity):
        """Enche o balão baseado na intensidade do sopro"""
        # Calcula crescimento baseado na intensidade
        growth_rate = intensity * 2.0  # Taxa de crescimento
        
        # Atualiza o nível de enchimento
        self.balloon["fill_level"] = min(1.0, self.balloon["fill_level"] + growth_rate * 0.02)
        
        # Calcula o raio atual
        self.balloon["current_radius"] = self.balloon["base_radius"] + \
            (self.balloon["max_radius"] - self.balloon["base_radius"]) * self.balloon["fill_level"]
        
        # Atualiza a cor baseada no enchimento
        self._update_balloon_color()
        
        # Verifica se completou o nível
        if self.balloon["current_radius"] >= self.target_size and not self.level_completed:
            self._complete_level()
    
    def _update_balloon_color(self):
        """Atualiza a cor do balão baseada no nível de enchimento"""
        fill_level = self.balloon["fill_level"]
        
        if fill_level < 0.3:
            # Vermelho quando pequeno
            self.balloon["color"] = (255, 100, 100)
        elif fill_level < 0.6:
            # Laranja quando médio
            self.balloon["color"] = (255, 150, 50)
        elif fill_level < 0.9:
            # Amarelo quando grande
            self.balloon["color"] = (255, 200, 50)
        else:
            # Verde quando muito grande
            self.balloon["color"] = (100, 255, 100)
    
    def _create_blow_particles(self, intensity):
        """Cria partículas visuais do sopro"""
        if random.random() < intensity * 0.3:  # 30% de chance baseada na intensidade
            particle = {
                'x': self.balloon["x"] + random.randint(-20, 20),
                'y': self.balloon["y"] + random.randint(-20, 20),
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(-2, 2),
                'size': random.randint(2, 6),
                'color': (255, 255, 255),
                'life': 1.0,
                'max_life': 1.0
            }
            self.balloon["blow_particles"].append(particle)
    
    def _end_blow(self):
        """Processa o fim de um sopro"""
        if self.balloon["fill_level"] > 0.8:
            self.perfect_blows += 1
            self.combo += 1
            self._add_feedback("Perfeito!", (100, 255, 100))
        elif self.balloon["fill_level"] > 0.5:
            self.combo += 1
            self._add_feedback("Bom!", (255, 200, 100))
        else:
            self.combo = 0
            self._add_feedback("Continue tentando!", (255, 150, 150))
        
        self.max_combo = max(self.max_combo, self.combo)
        self.score += int(self.balloon["fill_level"] * 100) * (1 + self.combo * 0.1)
    
    def _complete_level(self):
        """Completa o nível atual"""
        self.level_completed = True
        self.level += 1
        self.target_size = min(200, self.target_size + 20)
        
        # Cria efeito de explosão
        self._create_explosion_effect()
        
        # Adiciona feedback
        self._add_feedback(f"Nível {self.level - 1} Completo!", (100, 255, 100))
        
        # Reseta o balão para o próximo nível
        self.balloon["fill_level"] = 0.0
        self.balloon["current_radius"] = self.balloon["base_radius"]
        self.balloon["color"] = (255, 100, 100)
        self.level_completed = False
        self.level_start_time = time.time()
    
    def _create_explosion_effect(self):
        """Cria efeito de explosão quando completa o nível"""
        for _ in range(20):
            effect = {
                'x': self.balloon["x"],
                'y': self.balloon["y"],
                'vx': random.uniform(-5, 5),
                'vy': random.uniform(-5, 5),
                'size': random.randint(5, 15),
                'color': random.choice([
                    (255, 100, 100),
                    (255, 200, 100),
                    (255, 255, 100),
                    (100, 255, 100)
                ]),
                'life': 2.0,
                'max_life': 2.0
            }
            self.explosion_effects.append(effect)
    
    def _add_feedback(self, message, color):
        """Adiciona mensagem de feedback"""
        self.feedback_messages.append({
            'text': message,
            'color': color,
            'life': 2.0,
            'max_life': 2.0,
            'x': self.balloon["x"],
            'y': self.balloon["y"] - 50
        })
    
    def _update_balloon_physics(self, dt):
        """Atualiza a física do balão (esvaziamento natural)"""
        if not self.balloon["is_blowing"] and self.balloon["fill_level"] > 0:
            # Esvazia gradualmente
            self.balloon["fill_level"] = max(0, self.balloon["fill_level"] - self.balloon["deflate_speed"] * dt)
            self.balloon["current_radius"] = self.balloon["base_radius"] + \
                (self.balloon["max_radius"] - self.balloon["base_radius"]) * self.balloon["fill_level"]
            self._update_balloon_color()
        
        # Atualiza animações do balão
        self._update_balloon_animations(dt)
    
    def _update_balloon_animations(self, dt):
        """Atualiza as animações do balão"""
        current_time = time.time()
        
        # Animação de flutuação vertical
        self.balloon["float_offset"] = math.sin(current_time * self.balloon["float_speed"]) * 3
        
        # Animação de balanço lateral
        self.balloon["sway_offset"] = math.sin(current_time * self.balloon["sway_speed"]) * 2
        
        # Efeito de pulsação quando está sendo soprado
        if self.balloon["is_blowing"]:
            self.balloon["pulse_scale"] = 1.0 + math.sin(current_time * self.balloon["pulse_speed"]) * 0.05
        else:
            self.balloon["pulse_scale"] = 1.0
    
    def _update_particles(self, dt):
        """Atualiza todas as partículas"""
        # Partículas de fundo
        for particle in self.background_particles:
            particle['x'] += math.cos(particle['direction']) * particle['speed']
            particle['y'] += math.sin(particle['direction']) * particle['speed']
            particle['life'] -= dt
            
            # Wrap around screen
            if particle['x'] < 0:
                particle['x'] = settings.SCREEN_WIDTH
            elif particle['x'] > settings.SCREEN_WIDTH:
                particle['x'] = 0
                
            if particle['y'] < 0:
                particle['y'] = settings.SCREEN_HEIGHT
            elif particle['y'] > settings.SCREEN_HEIGHT:
                particle['y'] = 0
            
            # Reseta partícula quando morre
            if particle['life'] <= 0:
                particle['x'] = random.randint(0, settings.SCREEN_WIDTH)
                particle['y'] = random.randint(0, settings.SCREEN_HEIGHT)
                particle['life'] = particle['max_life']
        
        # Partículas de sopro
        particles_to_remove = []
        for i, particle in enumerate(self.balloon["blow_particles"]):
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['life'] -= dt
            
            if particle['life'] <= 0:
                particles_to_remove.append(i)
        
        for i in reversed(particles_to_remove):
            self.balloon["blow_particles"].pop(i)
        
        # Efeitos de explosão
        effects_to_remove = []
        for i, effect in enumerate(self.explosion_effects):
            effect['x'] += effect['vx']
            effect['y'] += effect['vy']
            effect['life'] -= dt
            
            if effect['life'] <= 0:
                effects_to_remove.append(i)
        
        for i in reversed(effects_to_remove):
            self.explosion_effects.pop(i)
        
        # Mensagens de feedback
        feedback_to_remove = []
        for i, feedback in enumerate(self.feedback_messages):
            feedback['life'] -= dt
            feedback['y'] -= 30 * dt  # Move para cima
            
            if feedback['life'] <= 0:
                feedback_to_remove.append(i)
        
        for i in reversed(feedback_to_remove):
            self.feedback_messages.pop(i)
    
    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.scene_manager.go_to_scene('WorldMapScene')
                elif event.key == pygame.K_c:
                    # Alterna visibilidade da câmera
                    self.show_camera = not self.show_camera
                    print(f"Câmera: {'Ligada' if self.show_camera else 'Desligada'}")
                elif event.key == pygame.K_r:
                    # Reseta o jogo
                    self._reset_game()
                elif event.key == pygame.K_SPACE:
                    # Toggle calibração
                    self.calibration_mode = not self.calibration_mode
                    if self.calibration_mode:
                        self.calibration_samples = []
                        print("Modo de calibração ativado - assopre algumas vezes")
                    else:
                        self._finish_calibration()
    
    def _reset_game(self):
        """Reseta o jogo para o estado inicial"""
        self.balloon["fill_level"] = 0.0
        self.balloon["current_radius"] = self.balloon["base_radius"]
        self.balloon["color"] = (255, 100, 100)
        self.balloon["is_blowing"] = False
        self.balloon["blow_particles"] = []
        
        self.score = 0
        self.combo = 0
        self.perfect_blows = 0
        self.total_blows = 0
        self.level = 1
        self.target_size = 80
        self.level_completed = False
        
        self.feedback_messages = []
        self.explosion_effects = []
    
    def _finish_calibration(self):
        """Finaliza a calibração do sopro"""
        if len(self.calibration_samples) > 0:
            avg_breath = sum(self.calibration_samples) / len(self.calibration_samples)
            self.breath_threshold = avg_breath * 0.5  # 50% da média
            self.breath_sensitivity = 1.0 / max(0.1, avg_breath)  # Inverso da média
            print(f"Calibração concluída - Threshold: {self.breath_threshold:.3f}, Sensibilidade: {self.breath_sensitivity:.3f}")
        self.calibration_mode = False
    
    def update(self):
        current_time = time.time()
        dt = 1.0 / 60.0  # Assume 60 FPS
        
        # Detecta sopro
        self._detect_breath()
        
        # Atualiza física do balão
        self._update_balloon_physics(dt)
        
        # Atualiza partículas e efeitos
        self._update_particles(dt)
        
        # Atualiza câmera
        self.camera_frame = self.input_manager.get_camera_frame()
        
        # Calibração
        if self.calibration_mode:
            breath_intensity = self.input_manager.get_breath_intensity()
            if breath_intensity > 0.05:  # Threshold mínimo para calibração
                self.calibration_samples.append(breath_intensity)
                if len(self.calibration_samples) > 50:  # Limita amostras
                    self.calibration_samples.pop(0)
    
    def draw(self, screen):
        # Fundo gradiente
        self._draw_gradient_background(screen)
        
        # Partículas de fundo
        self._draw_background_particles(screen)
        
        # Desenha o balão
        self._draw_balloon(screen)
        
        # Efeitos de explosão
        self._draw_explosion_effects(screen)
        
        # Partículas de sopro
        self._draw_blow_particles(screen)
        
        # Câmera
        if self.show_camera:
            self._draw_camera_feed(screen)
        
        # Interface do jogo
        self._draw_game_interface(screen)
        
        # Mensagens de feedback
        self._draw_feedback_messages(screen)
        
        # Modo de calibração
        if self.calibration_mode:
            self._draw_calibration_interface(screen)
    
    def _draw_gradient_background(self, screen):
        """Desenha fundo com gradiente"""
        for y in range(settings.SCREEN_HEIGHT):
            color_ratio = y / settings.SCREEN_HEIGHT
            color = (
                int(100 + color_ratio * 50),   # R
                int(150 + color_ratio * 50),   # G  
                int(200 + color_ratio * 30)    # B
            )
            pygame.draw.line(screen, color, (0, y), (settings.SCREEN_WIDTH, y))
    
    def _draw_background_particles(self, screen):
        """Desenha partículas de fundo"""
        for particle in self.background_particles:
            alpha = int(255 * (particle['life'] / particle['max_life']))
            color = (*particle['color'][:3], alpha)
            pygame.draw.circle(screen, particle['color'], 
                             (int(particle['x']), int(particle['y'])), 
                             particle['size'])
    
    def _draw_balloon(self, screen):
        """Desenha um balão realista e bonito"""
        # Aplica animações de posição
        x = self.balloon["x"] + self.balloon["sway_offset"]
        y = self.balloon["y"] + self.balloon["float_offset"]
        radius = int(self.balloon["current_radius"] * self.balloon["pulse_scale"])
        color = self.balloon["color"]
        
        # Cria superfície para o balão
        balloon_size = radius * 2 + 40
        balloon_surface = pygame.Surface((balloon_size, balloon_size), pygame.SRCALPHA)
        
        # Desenha o corpo principal do balão (forma de pêra realista)
        center_x, center_y = balloon_size // 2, balloon_size // 2
        
        # Corpo principal (forma de pêra)
        balloon_points = []
        for angle in range(0, 360, 5):
            rad = math.radians(angle)
            if angle < 180:  # Parte superior (mais larga)
                r = radius * (0.8 + 0.2 * math.cos(rad))
            else:  # Parte inferior (mais estreita)
                r = radius * (0.6 + 0.2 * math.cos(rad))
            px = center_x + r * math.cos(rad)
            py = center_y + r * math.sin(rad) * 0.8  # Achatamento vertical
            balloon_points.append((px, py))
        
        # Desenha o balão com gradiente
        if len(balloon_points) > 2:
            pygame.draw.polygon(balloon_surface, color, balloon_points)
            
            # Adiciona gradiente interno
            for i in range(1, radius // 3):
                inner_points = []
                for angle in range(0, 360, 10):
                    rad = math.radians(angle)
                    if angle < 180:
                        r = (radius - i) * (0.8 + 0.2 * math.cos(rad))
                    else:
                        r = (radius - i) * (0.6 + 0.2 * math.cos(rad))
                    px = center_x + r * math.cos(rad)
                    py = center_y + r * math.sin(rad) * 0.8
                    inner_points.append((px, py))
                
                if len(inner_points) > 2:
                    inner_color = tuple(max(0, c - i * 4) for c in color)
                    pygame.draw.polygon(balloon_surface, inner_color, inner_points, 2)
        
        # Desenha reflexo principal (grande e brilhante)
        if radius > 20:
            reflection_radius = max(12, radius // 2)
            reflection_x = center_x - radius // 3
            reflection_y = center_y - radius // 4
            
            # Reflexo principal
            pygame.draw.circle(balloon_surface, (255, 255, 255, 180), 
                             (int(reflection_x), int(reflection_y)), reflection_radius)
            
            # Reflexo secundário menor
            small_reflection_radius = max(6, radius // 4)
            small_reflection_x = reflection_x - radius // 4
            small_reflection_y = reflection_y - radius // 6
            pygame.draw.circle(balloon_surface, (255, 255, 255, 120), 
                             (int(small_reflection_x), int(small_reflection_y)), small_reflection_radius)
        
        # Desenha borda do balão
        if len(balloon_points) > 2:
            pygame.draw.polygon(balloon_surface, (0, 0, 0, 200), balloon_points, 2)
        
        # Desenha a boca do balão (bem na parte inferior)
        if radius > 15:
            mouth_width = max(20, radius // 1.5)
            mouth_height = max(12, radius // 3)
            mouth_x = x - mouth_width // 2
            mouth_y = y + int(radius * 0.4)  # Posiciona na parte inferior do balão
            
            # Boca principal (formato de elipse)
            mouth_rect = pygame.Rect(mouth_x, mouth_y, mouth_width, mouth_height)
            pygame.draw.ellipse(screen, (220, 220, 220), mouth_rect)
            pygame.draw.ellipse(screen, (180, 180, 180), mouth_rect, 2)
            
            # Detalhes internos da boca
            inner_mouth_rect = pygame.Rect(mouth_x + 3, mouth_y + 3, mouth_width - 6, mouth_height - 6)
            pygame.draw.ellipse(screen, (200, 200, 200), inner_mouth_rect)
            
            # Linha de dobra da boca
            fold_y = mouth_y + mouth_height // 2
            pygame.draw.line(screen, (160, 160, 160), 
                           (mouth_x + 5, fold_y), (mouth_x + mouth_width - 5, fold_y), 1)
        
        # Desenha a corda do balão (realista)
        if radius > 20:
            rope_start_x = x
            rope_start_y = y + int(radius * 0.4) + 15  # Conecta na boca
            rope_end_x = x + self.balloon["sway_offset"] * 0.3
            rope_end_y = y + int(radius * 0.4) + 80
            
            # Corda principal (mais grossa e realista)
            rope_points = []
            for i in range(0, 65, 2):
                t = i / 65.0
                # Curva natural da corda
                curve_x = rope_start_x + (rope_end_x - rope_start_x) * t + math.sin(t * math.pi) * 5
                curve_y = rope_start_y + (rope_end_y - rope_start_y) * t
                rope_points.append((curve_x, curve_y))
            
            # Desenha corda com gradiente
            for i in range(len(rope_points) - 1):
                color_intensity = int(120 - i * 1.5)
                rope_color = (color_intensity, color_intensity // 2, 0)
                pygame.draw.line(screen, rope_color, rope_points[i], rope_points[i + 1], 4)
            
            # Nó da corda (mais realista)
            knot_x = rope_start_x
            knot_y = rope_start_y + 8
            pygame.draw.circle(screen, (140, 70, 0), (int(knot_x), int(knot_y)), 4)
            pygame.draw.circle(screen, (100, 50, 0), (int(knot_x), int(knot_y)), 4, 2)
            
            # Detalhes do nó
            pygame.draw.circle(screen, (160, 80, 0), (int(knot_x - 1), int(knot_y - 1)), 2)
        
        # Desenha sombra do balão (mais realista)
        shadow_offset = 8
        shadow_scale = 0.8
        shadow_points = []
        for angle in range(0, 360, 10):
            rad = math.radians(angle)
            if angle < 180:
                r = (radius * shadow_scale) * (0.8 + 0.2 * math.cos(rad))
            else:
                r = (radius * shadow_scale) * (0.6 + 0.2 * math.cos(rad))
            px = x + shadow_offset + r * math.cos(rad)
            py = y + shadow_offset + r * math.sin(rad) * 0.8
            shadow_points.append((px, py))
        
        if len(shadow_points) > 2:
            shadow_surface = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(shadow_surface, (0, 0, 0, 40), shadow_points)
            screen.blit(shadow_surface, (0, 0))
        
        # Aplica o balão
        screen.blit(balloon_surface, (x - balloon_size // 2, y - balloon_size // 2))
    
    def _draw_explosion_effects(self, screen):
        """Desenha efeitos de explosão"""
        for effect in self.explosion_effects:
            alpha = int(255 * (effect['life'] / effect['max_life']))
            size = int(effect['size'] * (effect['life'] / effect['max_life']))
            pygame.draw.circle(screen, effect['color'], 
                             (int(effect['x']), int(effect['y'])), size)
    
    def _draw_blow_particles(self, screen):
        """Desenha partículas do sopro"""
        for particle in self.balloon["blow_particles"]:
            alpha = int(255 * (particle['life'] / particle['max_life']))
            pygame.draw.circle(screen, particle['color'], 
                             (int(particle['x']), int(particle['y'])), 
                             particle['size'])
    
    def _draw_camera_feed(self, screen):
        """Desenha o feed da câmera"""
        if self.camera_frame is not None:
            height, width = self.camera_frame.shape[:2]
            camera_width = 200
            camera_height = int(camera_width * height / width)
            
            camera_x = settings.SCREEN_WIDTH - camera_width - 20
            camera_y = 20
            
            frame_rgb = cv2.cvtColor(self.camera_frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(frame_rgb, (camera_width, camera_height))
            frame_flipped = cv2.flip(frame_resized, 1)
            frame_surface = pygame.surfarray.make_surface(frame_flipped.transpose(1, 0, 2))
            
            screen.blit(frame_surface, (camera_x, camera_y))
            
            # Título da câmera
            camera_title = self.small_font.render("Câmera", True, (255, 255, 255))
            screen.blit(camera_title, (camera_x, camera_y - 25))
    
    def _draw_game_interface(self, screen):
        """Desenha a interface do jogo"""
        # Título
        title_text = self.title_font.render("🎈 Jogo do Balão Mágico 🎈", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(settings.SCREEN_WIDTH // 2, 50))
        screen.blit(title_text, title_rect)
        
        # Informações do jogo
        info_y = 100
        info_items = [
            f"Nível: {self.level}",
            f"Pontuação: {self.score}",
            f"Combo: {self.combo}x",
            f"Perfeitos: {self.perfect_blows}/{self.total_blows}",
            f"Tamanho alvo: {self.target_size}px"
        ]
        
        for item in info_items:
            text_surf = self.font.render(item, True, (255, 255, 255))
            screen.blit(text_surf, (20, info_y))
            info_y += 35
        
        # Barra de progresso do nível
        if self.target_size > 0:
            progress = min(1.0, self.balloon["current_radius"] / self.target_size)
            bar_width = 300
            bar_height = 20
            bar_x = 20
            bar_y = info_y + 20
            
            # Fundo da barra
            pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
            
            # Progresso
            progress_width = int(bar_width * progress)
            color = (100, 255, 100) if progress >= 1.0 else (255, 200, 100)
            pygame.draw.rect(screen, color, (bar_x, bar_y, progress_width, bar_height))
            
            # Texto da barra
            bar_text = f"Progresso: {int(progress * 100)}%"
            text_surf = self.small_font.render(bar_text, True, (255, 255, 255))
            screen.blit(text_surf, (bar_x, bar_y - 25))
        
        # Instruções
        instructions = [
            "💨 Assopre no microfone para encher o balão",
            "🎯 Complete o tamanho alvo para passar de nível",
            "📷 C - Toggle câmera | R - Reset | ESPAÇO - Calibrar",
            "ESC - Voltar ao mapa"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_surf = self.small_font.render(instruction, True, (200, 200, 200))
            screen.blit(inst_surf, (20, settings.SCREEN_HEIGHT - 120 + i * 25))
    
    def _draw_feedback_messages(self, screen):
        """Desenha mensagens de feedback"""
        for feedback in self.feedback_messages:
            alpha = int(255 * (feedback['life'] / feedback['max_life']))
            text_surf = self.font.render(feedback['text'], True, feedback['color'])
            text_rect = text_surf.get_rect(center=(feedback['x'], feedback['y']))
            screen.blit(text_surf, text_rect)
    
    def _draw_calibration_interface(self, screen):
        """Desenha interface de calibração"""
        # Overlay escuro
        overlay = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Texto de calibração
        calib_text = self.title_font.render("CALIBRAÇÃO", True, (255, 255, 255))
        calib_rect = calib_text.get_rect(center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 - 50))
        screen.blit(calib_text, calib_rect)
        
        # Instruções
        inst_text = self.font.render("Assopre algumas vezes no microfone", True, (255, 255, 255))
        inst_rect = inst_text.get_rect(center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2))
        screen.blit(inst_text, inst_rect)
        
        # Progresso
        if len(self.calibration_samples) > 0:
            progress_text = f"Amostras coletadas: {len(self.calibration_samples)}/50"
            progress_surf = self.small_font.render(progress_text, True, (200, 200, 200))
            progress_rect = progress_surf.get_rect(center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 + 50))
            screen.blit(progress_surf, progress_rect)
        
        # Pressione ESPAÇO para finalizar
        space_text = self.small_font.render("Pressione ESPAÇO para finalizar", True, (200, 200, 200))
        space_rect = space_text.get_rect(center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 + 100))
        screen.blit(space_text, space_rect)
