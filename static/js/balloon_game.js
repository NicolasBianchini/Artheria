// balloon_game.js - Lógica do Jogo do Balão
class BalloonGame {
    constructor() {
        this.balloon = document.getElementById('balloon');
        this.balloonContainer = document.getElementById('balloonContainer');
        this.balloonRope = document.getElementById('balloonRope');
        this.balloonShadow = document.getElementById('balloonShadow');
        this.breathMeter = document.getElementById('breathMeter');
        this.breathValue = document.getElementById('breathValue');
        this.sizeMeter = document.getElementById('sizeMeter');
        this.sizeValue = document.getElementById('sizeValue');
        this.levelMeter = document.getElementById('levelMeter');
        this.levelValue = document.getElementById('levelValue');
        this.feedbackContainer = document.getElementById('feedbackContainer');
        this.calibrationModal = document.getElementById('calibrationModal');
        this.calibrationMeter = document.getElementById('calibrationMeter');
        this.calibrationText = document.getElementById('calibrationText');
        this.sampleCount = document.getElementById('sampleCount');
        this.finishCalibration = document.getElementById('finishCalibration');

        // Estado do jogo
        this.gameState = {
            balloonSize: 30,
            maxSize: 200,
            targetSize: 80,
            level: 1,
            score: 0,
            combo: 0,
            perfect: 0,
            isBlowing: false,
            breathIntensity: 0,
            calibrationSamples: [],
            isCalibrating: false
        };

        // Configurações
        this.config = {
            breathThreshold: 0.1,
            breathSensitivity: 2.0,
            deflateSpeed: 0.5,
            updateInterval: 100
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
        document.getElementById('calibrateBtn').addEventListener('click', () => this.startCalibration());
        document.getElementById('resetBtn').addEventListener('click', () => this.resetGame());
        document.getElementById('backBtn').addEventListener('click', () => window.location.href = '/');
        this.finishCalibration.addEventListener('click', () => this.finishCalibrationProcess());

        // Detecção de teclas
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                if (this.gameState.isCalibrating) {
                    this.finishCalibrationProcess();
                } else {
                    window.location.href = '/';
                }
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
        if (this.gameState.isCalibrating) {
            await this.updateCalibration();
        } else {
            await this.updateBreath();
            this.updateBalloon();
            this.updateDisplay();
        }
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
                this.inflateBalloon();
            } else {
                this.deflateBalloon();
            }

        } catch (error) {
            console.error('Erro ao obter intensidade do sopro:', error);
        }
    }

    startBlowing() {
        this.gameState.isBlowing = true;
        this.balloon.classList.add('blowing');
        this.createBlowParticles();
    }

    stopBlowing() {
        this.gameState.isBlowing = false;
        this.balloon.classList.remove('blowing');
        this.endBlow();
    }

    inflateBalloon() {
        const growthRate = this.gameState.breathIntensity * this.config.breathSensitivity;
        this.gameState.balloonSize = Math.min(
            this.gameState.maxSize,
            this.gameState.balloonSize + growthRate * 2
        );

        this.balloon.classList.add('growing');
        setTimeout(() => this.balloon.classList.remove('growing'), 300);

        this.createBlowParticles();
    }

    deflateBalloon() {
        if (this.gameState.balloonSize > 30) {
            this.gameState.balloonSize = Math.max(
                30,
                this.gameState.balloonSize - this.config.deflateSpeed
            );
        }
    }

    updateBalloon() {
        const size = this.gameState.balloonSize;
        const scale = size / 200;

        // Atualiza tamanho do balão
        this.balloonContainer.style.transform = `scale(${scale})`;

        // Atualiza posição da corda
        const ropeHeight = Math.max(50, size * 0.5);
        this.balloonRope.style.height = `${ropeHeight}px`;

        // Atualiza sombra
        const shadowScale = scale * 0.8;
        this.balloonShadow.style.transform = `translateX(-50%) scale(${shadowScale})`;

        // Verifica se completou o nível
        if (size >= this.gameState.targetSize && !this.balloon.classList.contains('level-complete')) {
            this.completeLevel();
        }
    }

    completeLevel() {
        this.balloon.classList.add('level-complete');
        this.gameState.level++;
        this.gameState.score += 100 * this.gameState.level;
        this.gameState.combo++;
        this.gameState.perfect++;
        this.gameState.targetSize = Math.min(200, this.gameState.targetSize + 20);

        this.showFeedback('Nível Completo!', '#4CAF50');
        this.createExplosionEffect();

        setTimeout(() => {
            this.balloon.classList.remove('level-complete');
            this.gameState.balloonSize = 30;
        }, 2000);
    }

    endBlow() {
        const size = this.gameState.balloonSize;
        const target = this.gameState.targetSize;

        if (size > target * 0.8) {
            this.gameState.combo++;
            this.gameState.score += 10 * this.gameState.combo;
            this.showFeedback('Perfeito!', '#4CAF50');
        } else if (size > target * 0.5) {
            this.gameState.combo++;
            this.gameState.score += 5 * this.gameState.combo;
            this.showFeedback('Bom!', '#FF9800');
        } else {
            this.gameState.combo = 0;
            this.showFeedback('Continue tentando!', '#F44336');
        }
    }

    createBlowParticles() {
        for (let i = 0; i < 3; i++) {
            setTimeout(() => {
                const particle = document.createElement('div');
                particle.className = 'effect-particle';
                particle.style.left = Math.random() * 100 + '%';
                particle.style.top = Math.random() * 50 + 50 + '%';
                this.feedbackContainer.appendChild(particle);

                setTimeout(() => {
                    if (particle.parentNode) {
                        particle.parentNode.removeChild(particle);
                    }
                }, 2000);
            }, i * 100);
        }
    }

    createExplosionEffect() {
        for (let i = 0; i < 15; i++) {
            setTimeout(() => {
                const particle = document.createElement('div');
                particle.className = 'effect-particle';
                particle.style.left = '50%';
                particle.style.top = '50%';
                particle.style.background = `hsl(${Math.random() * 60 + 300}, 70%, 60%)`;
                particle.style.width = Math.random() * 10 + 5 + 'px';
                particle.style.height = particle.style.width;
                this.feedbackContainer.appendChild(particle);

                // Anima partícula para fora
                const angle = (Math.PI * 2 * i) / 15;
                const distance = 100 + Math.random() * 50;
                const endX = Math.cos(angle) * distance;
                const endY = Math.sin(angle) * distance;

                particle.animate([
                    { transform: 'translate(0, 0) scale(1)', opacity: 1 },
                    { transform: `translate(${endX}px, ${endY}px) scale(0)`, opacity: 0 }
                ], {
                    duration: 1000,
                    easing: 'ease-out'
                }).onfinish = () => {
                    if (particle.parentNode) {
                        particle.parentNode.removeChild(particle);
                    }
                };
            }, i * 50);
        }
    }

    showFeedback(message, color) {
        const feedback = document.createElement('div');
        feedback.className = 'feedback-message';
        feedback.textContent = message;
        feedback.style.color = color;
        feedback.style.left = Math.random() * 200 - 100 + 'px';
        feedback.style.top = Math.random() * 100 - 50 + 'px';

        this.feedbackContainer.appendChild(feedback);

        setTimeout(() => {
            if (feedback.parentNode) {
                feedback.parentNode.removeChild(feedback);
            }
        }, 2000);
    }

    updateDisplay() {
        // Atualiza medidores
        const breathPercent = Math.min(100, (this.gameState.breathIntensity / 2) * 100);
        this.breathMeter.style.width = breathPercent + '%';
        this.breathValue.textContent = Math.round(breathPercent) + '%';

        const sizePercent = (this.gameState.balloonSize / this.gameState.maxSize) * 100;
        this.sizeMeter.style.width = sizePercent + '%';
        this.sizeValue.textContent = Math.round(this.gameState.balloonSize) + 'px';

        const levelPercent = (this.gameState.balloonSize / this.gameState.targetSize) * 100;
        this.levelMeter.style.width = Math.min(100, levelPercent) + '%';
        this.levelValue.textContent = Math.round(Math.min(100, levelPercent)) + '%';

        // Atualiza pontuação
        document.getElementById('level').textContent = this.gameState.level;
        document.getElementById('score').textContent = this.gameState.score;
        document.getElementById('combo').textContent = this.gameState.combo + 'x';
        document.getElementById('perfect').textContent = this.gameState.perfect;
    }

    startCalibration() {
        this.gameState.isCalibrating = true;
        this.gameState.calibrationSamples = [];
        this.calibrationModal.classList.add('active');
        this.calibrationText.textContent = 'Aguardando sopro...';
        this.sampleCount.textContent = '0';
        this.finishCalibration.disabled = true;
    }

    async updateCalibration() {
        try {
            const response = await fetch('/api/breath-intensity');
            const data = await response.json();
            const intensity = data.intensity;

            if (intensity > 0.05) {
                this.gameState.calibrationSamples.push(intensity);
                if (this.gameState.calibrationSamples.length > 50) {
                    this.gameState.calibrationSamples.shift();
                }

                this.calibrationText.textContent = 'Coletando amostras...';
                this.sampleCount.textContent = this.gameState.calibrationSamples.length;

                if (this.gameState.calibrationSamples.length >= 10) {
                    this.finishCalibration.disabled = false;
                }
            }

            // Atualiza medidor de calibração
            const calibPercent = Math.min(100, (intensity / 2) * 100);
            this.calibrationMeter.style.width = calibPercent + '%';

        } catch (error) {
            console.error('Erro na calibração:', error);
        }
    }

    finishCalibrationProcess() {
        if (this.gameState.calibrationSamples.length > 0) {
            const avgBreath = this.gameState.calibrationSamples.reduce((a, b) => a + b, 0) / this.gameState.calibrationSamples.length;
            this.config.breathThreshold = avgBreath * 0.5;
            this.config.breathSensitivity = 1.0 / Math.max(0.1, avgBreath);

            // Envia calibração para o servidor
            fetch('/api/calibrate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ multiplier: this.config.breathSensitivity })
            });

            this.showFeedback('Calibração concluída!', '#4CAF50');
        }

        this.gameState.isCalibrating = false;
        this.calibrationModal.classList.remove('active');
    }

    resetGame() {
        this.gameState = {
            balloonSize: 30,
            maxSize: 200,
            targetSize: 80,
            level: 1,
            score: 0,
            combo: 0,
            perfect: 0,
            isBlowing: false,
            breathIntensity: 0,
            calibrationSamples: [],
            isCalibrating: false
        };

        this.balloon.classList.remove('blowing', 'growing', 'level-complete');
        this.updateDisplay();
        this.showFeedback('Jogo resetado!', '#2196F3');
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Inicializa o jogo quando a página carrega
document.addEventListener('DOMContentLoaded', () => {
    new BalloonGame();
});
