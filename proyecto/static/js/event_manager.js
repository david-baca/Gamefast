/**
 * Sistema de Eventos Reactivo para actualizaciones automáticas
 */

class EventManager {
    constructor(salaNombre, personaje, esSm = false) {
        this.sala = salaNombre;
        this.personaje = personaje;
        this.esSm = esSm;
        this.eventHandlers = new Map();
        this.dataCache = new Map();
        this.init();
    }
    
    init() {
        // Configurar WebSocket para eventos
        this.ws = new GameWebSocket(this.sala, this.personaje, this.personaje, this.esSm);
        
        // Registrar handlers de eventos globales
        this.setupDefaultHandlers();
        
        // Solicitar estado inicial
        this.refreshAll();
    }
    
    setupDefaultHandlers() {
        // Mapeo de eventos WebSocket a funciones de actualización
        const eventMap = {
            'nuevo_jugador': () => this.refreshPlayers(),
            'jugador_salio': () => this.refreshPlayers(),
            'dano_aplicado': (data) => this.handleDamage(data),
            'curacion_aplicada': (data) => this.handleHealing(data),
            'ronda_avanzada': () => this.refreshRound(),
            'proteccion_actualizada': () => this.refreshProtection()
        };
        
        // Registrar cada evento
        Object.entries(eventMap).forEach(([event, handler]) => {
            this.ws.on(event, handler);
        });
    }
    
    // Sistema de suscripción para componentes específicos
    subscribe(section, refreshFunction) {
        if (!this.eventHandlers.has(section)) {
            this.eventHandlers.set(section, []);
        }
        this.eventHandlers.get(section).push(refreshFunction);
        
        // Ejecutar inmediatamente para cargar datos iniciales
        refreshFunction();
    }
    
    // Trigger manual de actualización
    triggerRefresh(section, data = null) {
        const handlers = this.eventHandlers.get(section) || [];
        handlers.forEach(handler => handler(data));
    }
    
    // Funciones de actualización específicas
    async refreshPlayers() {
        console.log('🔄 Actualizando lista de jugadores');
        try {
            const players = await GameAPI.obtenerJugadoresSala(this.sala);
            this.dataCache.set('players', players);
            this.triggerRefresh('players-panel', players);
        } catch (error) {
            console.error('Error refrescando jugadores:', error);
        }
    }
    
    async refreshPlayerStatus(playerName = null) {
        const target = playerName || this.personaje;
        console.log(`🔄 Actualizando estado de: ${target}`);
        
        try {
            const status = await GameAPI.obtenerEstadoJugador(target);
            this.dataCache.set(`player_${target}`, status);
            
            // Actualizar panel específico
            if (target === this.personaje) {
                this.triggerRefresh('character-sheet', status);
            } else {
                this.triggerRefresh('player-status', { player: target, status });
            }
        } catch (error) {
            console.error(`Error refrescando estado de ${target}:`, error);
        }
    }
    
    async refreshRound() {
        console.log('🔄 Actualizando ronda');
        try {
            const salaData = await GameAPI.obtenerEstadoSala(this.sala);
            this.dataCache.set('round', salaData.sala.ronda_actual);
            this.triggerRefresh('round-display', salaData.sala.ronda_actual);
        } catch (error) {
            console.error('Error refrescando ronda:', error);
        }
    }
    
    async refreshProtection() {
        console.log('🔄 Actualizando protección');
        try {
            const salaData = await GameAPI.obtenerEstadoSala(this.sala);
            this.dataCache.set('protection', salaData.sala);
            this.triggerRefresh('protection-display', salaData.sala);
        } catch (error) {
            console.error('Error refrescando protección:', error);
        }
    }
    
    handleDamage(data) {
        console.log('💥 Evento de daño recibido:', data);
        // Actualizar jugador afectado
        if (data.objetivo === this.personaje || data.objetivo === 'todos') {
            this.refreshPlayerStatus(this.personaje);
        }
        
        // Si es SM, actualizar todos los jugadores
        if (this.esSm) {
            this.refreshPlayers();
        }
    }
    
    handleHealing(data) {
        console.log('💚 Evento de curación recibido:', data);
        // Actualizar jugador afectado
        if (data.objetivo === this.personaje || data.objetivo === 'todos') {
            this.refreshPlayerStatus(this.personaje);
        }
        
        // Si es SM, actualizar todos los jugadores
        if (this.esSm) {
            this.refreshPlayers();
        }
    }
    
    // Refrescar todo el estado inicial
    async refreshAll() {
        console.log('🚀 Refrescando todo el estado');
        await Promise.all([
            this.refreshPlayers(),
            this.refreshPlayerStatus(),
            this.refreshRound(),
            this.refreshProtection()
        ]);
    }
    
    // Métodos auxiliares
    getCachedData(key) {
        return this.dataCache.get(key);
    }
    
    clearCache() {
        this.dataCache.clear();
    }
}

// Exportar para uso global
if (typeof window !== 'undefined') {
    window.EventManager = EventManager;
}