// boat_game.js - Lógica do Jogo do Barco
class BoatGame {
    constructor() {
        this.boat = document.getElementById('boat');
        this.sail = document.getElementById('sail');
        this.wake = document.getElementById('wake');
        this.waterParticles = document.getElementById('waterParticles');
        this.breathMeter = document.getElementById('breathMeter');
        this.breathValue = document.getElementById('breathValue');
        this.speedMeter = document.getElementById('speedMeter');
        this.speedValue = document.getElementById('speedValue');
        this.distance = document.getElementById('distance');
        this.score = document.getElementById('score');

        // Estado do jogo
        this.gameState = {
            boatPosition: 20, // Porcentagem da tela
            speed: 0,
            maxSpeed: 100,
            distance: 0,
            score: 0,
            isBlowing: false,
            breathIntensity: 0,
            windDirection: 1, // 1 = direita, -1 = esquerda
            wavePhase: 0
        };

        // Configurações
        this.config = {
            breathThreshold: 0.1,
            speedMultiplier: 2.0,
            friction: 0.95,
            updateInterval: 50
        };

        this.init();
    }

    init() {
        this.setupEventListeners();
        this.startGameLoop();
        this.updateDisplay();
    }

    setupEventListeners() {
        // Botões de controle
        document.getElementById('calibrateBtn').addEventListener('click', () => this.calibrate());
        document.getElementById('backBtn').addEventListener('click', () => window.location.href = '/');

        // Detecção de teclas
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                window.location.href = '/';
            }
        });
    }

    async startGameLoop() {
        while (true) {
            await this.updateGame();
            await this.sleep(this.config.updateInterval);
        }
    }

    async updateGame() {
        await this.updateBreath();
        this.updateBoat();
        this.updateWaves();
        this.updateParticles();
        this.updateDisplay();
    }

    async updateBreath() {
        try {
            const response = await fetch('/api/breath-intensity');
            const data = await response.json();
            this.gameState.breathIntensity = data.intensity;

            const isBlowing = this.gameState.breathIntensity > this.config.breathThreshold;

            if (isBlowing && !this.gameState.isBlowing) {
                this.startBlowing();
            } else if (!isBlowing && this.gameState.isBlowing) {
                this.stopBlowing();
            }

            if (isBlowing) {
                this.accelerateBoat();
            } else {
                this.decelerateBoat();
            }

        } catch (error) {
            console.error('Erro ao obter intensidade do sopro:', error);
        }
    }

    startBlowing() {
        this.gameState.isBlowing = true;
        this.boat.classList.add('moving');
        this.createWindEffect();
    }

    stopBlowing() {
        this.gameState.isBlowing = false;
        this.boat.classList.remove('moving');
    }

    accelerateBoat() {
        const acceleration = this.gameState.breathIntensity * this.config.speedMultiplier;
        this.gameState.speed = Math.min(
            this.gameState.maxSpeed,
            this.gameState.speed + acceleration
        );

        // Muda direção do vento ocasionalmente
        if (Math.random() < 0.01) {
            this.gameState.windDirection *= -1;
        }
    }

    decelerateBoat() {
        this.gameState.speed *= this.config.friction;
        if (this.gameState.speed < 0.1) {
            this.gameState.speed = 0;
        }
    }

    updateBoat() {
        // Move o barco baseado na velocidade
        if (this.gameState.speed > 0) {
            this.gameState.boatPosition += (this.gameState.speed / 100) * this.gameState.windDirection;
            this.gameState.boatPosition = Math.max(5, Math.min(95, this.gameState.boatPosition));

            // Atualiza distância percorrida
            this.gameState.distance += this.gameState.speed / 10;
            this.gameState.score += this.gameState.speed / 5;
        }

        // Atualiza posição do barco
        this.boat.style.left = this.gameState.boatPosition + '%';

        // Atualiza direção da vela baseada no vento
        const sailRotation = this.gameState.windDirection * 15;
        this.sail.style.transform = `rotate(${sailRotation}deg)`;

        // Atualiza efeito de estela
        if (this.gameState.speed > 10) {
            this.wake.style.opacity = '1';
            this.wake.style.transform = `scale(${this.gameState.speed / 50})`;
        } else {
            this.wake.style.opacity = '0';
        }
    }

    updateWaves() {
        this.gameState.wavePhase += 0.1;

        // Anima as ondas
        const waves = document.querySelectorAll('.wave');
        waves.forEach((wave, index) => {
            const offset = Math.sin(this.gameState.wavePhase + index) * 10;
            wave.style.transform = `translateY(${offset}px)`;
        });
    }

    updateParticles() {
        // Cria partículas de água quando o barco está se movendo
        if (this.gameState.speed > 20 && Math.random() < 0.3) {
            this.createWaterParticle();
        }
    }

    createWaterParticle() {
        const particle = document.createElement('div');
        particle.className = 'water-particle';
        particle.style.left = this.gameState.boatPosition + '%';
        particle.style.top = '60%';
        particle.style.left = (this.gameState.boatPosition + Math.random() * 4 - 2) + '%';

        this.waterParticles.appendChild(particle);

        // Anima a partícula
        particle.animate([
            { transform: 'translateY(0) scale(1)', opacity: 1 },
            { transform: 'translateY(-50px) scale(0.5)', opacity: 0 }
        ], {
            duration: 2000,
            easing: 'ease-out'
        }).onfinish = () => {
            if (particle.parentNode) {
                particle.parentNode.removeChild(particle);
            }
        };
    }

    createWindEffect() {
        // Cria partículas de vento
        for (let i = 0; i < 5; i++) {
            setTimeout(() => {
                const particle = document.createElement('div');
                particle.className = 'particle';
                particle.style.left = Math.random() * 100 + '%';
                particle.style.top = Math.random() * 100 + '%';
                particle.style.background = 'rgba(255, 255, 255, 0.6)';
                particle.style.width = Math.random() * 4 + 2 + 'px';
                particle.style.height = particle.style.width;

                document.querySelector('.particles').appendChild(particle);

                // Anima partícula
                const endX = Math.random() * 200 - 100;
                const endY = Math.random() * 200 - 100;

                particle.animate([
                    { transform: 'translate(0, 0) scale(1)', opacity: 1 },
                    { transform: `translate(${endX}px, ${endY}px) scale(0)`, opacity: 0 }
                ], {
                    duration: 3000,
                    easing: 'ease-out'
                }).onfinish = () => {
                    if (particle.parentNode) {
                        particle.parentNode.removeChild(particle);
                    }
                };
            }, i * 100);
        }
    }

    updateDisplay() {
        // Atualiza medidor de sopro
        const breathPercent = Math.min(100, (this.gameState.breathIntensity / 2) * 100);
        this.breathMeter.style.width = breathPercent + '%';
        this.breathValue.textContent = Math.round(breathPercent) + '%';

        // Atualiza medidor de velocidade
        const speedPercent = (this.gameState.speed / this.gameState.maxSpeed) * 100;
        this.speedMeter.style.width = speedPercent + '%';
        this.speedValue.textContent = Math.round(this.gameState.speed) + ' km/h';

        // Atualiza distância e pontuação
        this.distance.textContent = Math.round(this.gameState.distance) + ' m';
        this.score.textContent = Math.round(this.gameState.score);
    }

    async calibrate() {
        try {
            const response = await fetch('/api/calibrate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ multiplier: 1.5 })
            });

            if (response.ok) {
                this.showNotification('Calibração concluída!', 'success');
            }
        } catch (error) {
            console.error('Erro na calibração:', error);
            this.showNotification('Erro na calibração', 'error');
        }
    }

    showNotification(message, type) {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'success' ? '#4CAF50' : '#F44336'};
            color: white;
            padding: 15px 20px;
            border-radius: 5px;
            z-index: 1000;
            font-weight: 600;
        `;

        document.body.appendChild(notification);

        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 3000);
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Inicializa o jogo quando a página carrega
document.addEventListener('DOMContentLoaded', () => {
    new BoatGame();
});
