/**
 * Componente UI para jugadores con actualización automática
 */

class PlayerUI {
    constructor(eventManager) {
        this.eventManager = eventManager;
        this.initComponents();
    }
    
    initComponents() {
        // Suscribir componentes a eventos
        this.eventManager.subscribe('character-sheet', (data) => this.updateCharacterSheet(data));
        this.eventManager.subscribe('players-panel', (data) => this.updatePlayersPanel(data));
        this.eventManager.subscribe('round-display', (data) => this.updateRoundDisplay(data));
        this.eventManager.subscribe('protection-display', (data) => this.updateProtectionDisplay(data));
    }
    
    updateCharacterSheet(playerData) {
        console.log('📊 Actualizando ficha de personaje:', playerData);
        
        if (playerData) {
            // Actualizar nivel
            const nivelEl = document.getElementById('nivel');
            if (nivelEl) nivelEl.textContent = playerData.nivel || 1;
            
            // Actualizar armadura
            const armaduraEl = document.getElementById('armadura');
            if (armaduraEl) armaduraEl.textContent = playerData.armadura || 10;
            
            // Actualizar experiencia
            const expEl = document.getElementById('experiencia');
            if (expEl) expEl.textContent = playerData.experiencia || 0;
            
            // Actualizar salud
            this.updateHealthBar(playerData.vida_actual, playerData.vida_maxima);
        }
    }
    
    updateHealthBar(current, max) {
        const healthFill = document.getElementById('health-fill');
        const healthText = document.getElementById('health-text');
        const healthPercent = document.getElementById('health-percent');
        
        if (!healthFill || !healthText) return;
        
        const percentage = (current / max) * 100;
        healthFill.style.width = `${percentage}%`;
        healthText.textContent = `${current}/${max}`;
        
        if (healthPercent) {
            healthPercent.textContent = `${Math.round(percentage)}%`;
        }
        
        // Cambiar color según salud
        if (percentage > 60) {
            healthFill.style.background = 'linear-gradient(90deg, #38a169, #34D399)';
        } else if (percentage > 30) {
            healthFill.style.background = 'linear-gradient(90deg, #d69e2e, #ed8936)';
        } else {
            healthFill.style.background = 'linear-gradient(90deg, #e53e3e, #f56565)';
        }
    }
    
    updatePlayersPanel(playersData) {
        console.log('👥 Actualizando panel de jugadores:', playersData);
        const playersList = document.getElementById('players-list');
        const playerCount = document.getElementById('player-count');
        
        if (!playersList) return;
        
        if (!playersData || !playersData.jugadores || playersData.jugadores.length === 0) {
            playersList.innerHTML = `
                <div style="text-align: center; padding: 20px; color: #a0aec0;">
                    Esperando jugadores...
                </div>
            `;
            if (playerCount) playerCount.textContent = '0';
            return;
        }
        
        if (playerCount) {
            playerCount.textContent = playersData.jugadores.length;
        }
        
        // Generar HTML de jugadores
        playersList.innerHTML = playersData.jugadores.map(player => `
            <div class="player-card" id="player-card-${player.personaje}">
                <div class="player-header">
                    <div class="player-name">${player.personaje}</div>
                    <div class="player-class">${player.clase}</div>
                </div>
                <div class="health-bar">
                    <div class="health-fill" style="width: ${(player.vida_actual / player.vida_maxima) * 100}%"></div>
                    <div class="health-text">${player.vida_actual}/${player.vida_maxima}</div>
                </div>
                <div class="player-stats">
                    <div class="stat">Nivel <span>${player.nivel}</span></div>
                    <div class="stat">CA <span>${player.armadura}</span></div>
                </div>
            </div>
        `).join('');
    }
    
    updateRoundDisplay(round) {
        const roundEl = document.getElementById('current-round');
        if (roundEl) {
            roundEl.textContent = round || 1;
        }
    }
    
    updateProtectionDisplay(protectionData) {
        // Implementar según necesites
        console.log('🛡️ Datos de protección:', protectionData);
    }
}

// Exportar
if (typeof window !== 'undefined') {
    window.PlayerUI = PlayerUI;
}