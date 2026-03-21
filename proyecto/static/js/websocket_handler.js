/**
 * Manejador de WebSocket para notificaciones de eventos
 */

class GameWebSocket {
    constructor(salaNombre, usuario, personaje, esSm = false) {
        this.sala = salaNombre;
        this.usuario = usuario;
        this.personaje = personaje;
        this.esSm = esSm;
        this.ws = null;
        this.eventHandlers = {};
        this.connect();
    }
    
    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const params = `usuario=${encodeURIComponent(this.usuario)}&personaje=${encodeURIComponent(this.personaje)}&es_sm=${this.esSm}`;
        this.ws = new WebSocket(`${protocol}//${window.location.host}/ws/game/${this.sala}/?${params}`);
        
        this.ws.onopen = () => {
            console.log('✅ WebSocket conectado');
            if (this.eventHandlers['connected']) {
                this.eventHandlers['connected']();
            }
        };
        
        this.ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                const handler = this.eventHandlers[data.evento];
                
                if (handler) {
                    handler(data.data);
                }
                
                // Handler global
                if (this.eventHandlers['*']) {
                    this.eventHandlers['*'](data.evento, data.data);
                }
            } catch (error) {
                console.error('Error procesando mensaje WebSocket:', error);
            }
        };
        
        this.ws.onclose = () => {
            console.log('❌ WebSocket desconectado');
            if (this.eventHandlers['disconnected']) {
                this.eventHandlers['disconnected']();
            }
            
            // Reconectar después de 3 segundos
            setTimeout(() => this.connect(), 3000);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
    }
    
    on(evento, handler) {
        this.eventHandlers[evento] = handler;
    }
    
    emit(evento, data = {}) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                evento: evento,
                data: data
            }));
            return true;
        }
        return false;
    }
    
    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }
}

// Exportar para uso global
if (typeof window !== 'undefined') {
    window.GameWebSocket = GameWebSocket;
}
