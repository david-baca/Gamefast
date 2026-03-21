/**
 * Script principal que inicia todo el sistema
 */

class GameController {
    static init() {
        // Obtener parámetros de la URL
        const urlParams = new URLSearchParams(window.location.search);
        const sala = document.body.dataset.sala || urlParams.get('sala');
        const usuario = document.body.dataset.usuario || urlParams.get('usuario');
        const personaje = document.body.dataset.personaje || urlParams.get('personaje') || usuario;
        const esSm = document.body.dataset.esSm === 'true' || urlParams.get('es_sm') === 'true';
        
        if (!sala || !usuario) {
            console.error('❌ Faltan parámetros necesarios');
            return;
        }
        
        console.log(`🎮 Iniciando juego para ${personaje} en sala ${sala}`);
        
        // Inicializar gestor de eventos
        window.eventManager = new EventManager(sala, personaje, esSm);
        
        // Inicializar UI según el tipo de usuario
        if (esSm) {
            this.initSMInterface(eventManager);
        } else {
            this.initPlayerInterface(eventManager);
        }
        
        // Configurar recarga automática periódica (cada 30 segundos)
        setInterval(() => {
            console.log('🔄 Recarga periódica de estado');
            eventManager.refreshAll();
        }, 30000);
    }
    
    static initPlayerInterface(eventManager) {
        console.log('👤 Inicializando interfaz de jugador');
        window.playerUI = new PlayerUI(eventManager);
        
        // Actualizar hora periódicamente
        setInterval(() => {
            const now = new Date();
            const timeEl = document.getElementById('current-time');
            if (timeEl) {
                timeEl.textContent = now.toLocaleTimeString();
            }
        }, 1000);
    }
    
    static initSMInterface(eventManager) {
        console.log('🎭 Inicializando interfaz de Script Master');
        window.smUI = new PlayerUI(eventManager);
        
        // Configurar controles SM específicos
        this.setupSMControls(eventManager);
    }
    
    static setupSMControls(eventManager) {
        // Configurar botones de acción
        document.querySelectorAll('[data-action]').forEach(button => {
            button.addEventListener('click', async (e) => {
                e.preventDefault();
                const action = button.dataset.action;
                const target = button.dataset.target;
                
                switch(action) {
                    case 'damage':
                        await this.applyDamage(eventManager, target);
                        break;
                    case 'heal':
                        await this.applyHealing(eventManager, target);
                        break;
                    case 'next-round':
                        await this.nextRound(eventManager);
                        break;
                    case 'refresh':
                        eventManager.refreshAll();
                        break;
                }
            });
        });
    }
    
    static async applyDamage(eventManager, target) {
        const amount = prompt(`¿Cuánto daño aplicar a ${target}?`, '10');
        const type = prompt('¿Tipo de daño? (fisico, magico, fuego)', 'fisico');
        
        if (amount && target) {
            try {
                await GameAPI.aplicarDano({
                    objetivo_nombre: target,
                    cantidad: parseInt(amount),
                    tipo_dano: type
                });
                
                // Notificar por WebSocket
                eventManager.ws.notificarDano(target, parseInt(amount), type);
                
                // Actualizar estado
                setTimeout(() => eventManager.refreshPlayers(), 500);
            } catch (error) {
                console.error('Error aplicando daño:', error);
                alert('Error aplicando daño');
            }
        }
    }
    
    static async applyHealing(eventManager, target) {
        const amount = prompt(`¿Cuánta curación aplicar a ${target}?`, '10');
        
        if (amount && target) {
            try {
                await GameAPI.aplicarCuracion({
                    objetivo_nombre: target,
                    cantidad: parseInt(amount)
                });
                
                // Notificar por WebSocket
                eventManager.ws.notificarCuracion(target, parseInt(amount));
                
                // Actualizar estado
                setTimeout(() => eventManager.refreshPlayers(), 500);
            } catch (error) {
                console.error('Error aplicando curación:', error);
                alert('Error aplicando curación');
            }
        }
    }
    
    static async nextRound(eventManager) {
        try {
            await GameAPI.siguienteRonda(eventManager.sala);
            eventManager.ws.notificarRondaAvanzada();
            setTimeout(() => eventManager.refreshRound(), 500);
        } catch (error) {
            console.error('Error avanzando ronda:', error);
            alert('Error avanzando ronda');
        }
    }
}

// Iniciar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    GameController.init();
});