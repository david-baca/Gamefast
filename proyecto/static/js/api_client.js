/**
 * Cliente API para comunicación con el backend
 */

class GameAPI {
    static baseUrl = '/api';
    
    static async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };
        
        try {
            const response = await fetch(url, { ...defaultOptions, ...options });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error en la solicitud');
            }
            
            return await response.json();
        } catch (error) {
            console.error(`API Error (${endpoint}):`, error);
            throw error;
        }
    }
    
    // Salas
    static async listarSalas() {
        return await this.request('/salas/');
    }
    
    static async crearSala(data) {
        return await this.request('/crear-sala/', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    static async unirseSala(data) {
        return await this.request('/unirse-sala/', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    static async obtenerEstadoSala(nombreSala) {
        return await this.request(`/sala/${nombreSala}/estado/`);
    }
    
    // Jugadores
    static async obtenerJugadoresSala(nombreSala) {
        return await this.request(`/sala/${nombreSala}/jugadores/`);
    }
    
    static async obtenerEstadoJugador(personaje) {
        return await this.request(`/jugador/${personaje}/`);
    }
    
    // Combate
    static async aplicarDano(data) {
        return await this.request('/aplicar-dano/', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    static async aplicarCuracion(data) {
        return await this.request('/aplicar-curacion/', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    // Acciones SM
    static async ejecutarAccionSM(nombreSala, accion, data = {}) {
        return await this.request(`/sala/${nombreSala}/acciones/`, {
            method: 'POST',
            body: JSON.stringify({ accion, ...data })
        });
    }
    
    static async actualizarProteccion(nombreSala, data) {
        return await this.request(`/sala/${nombreSala}/proteccion/`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    static async siguienteRonda(nombreSala) {
        return await this.request(`/sala/${nombreSala}/ronda/`, {
            method: 'POST'
        });
    }
}

// Exportar para uso global
if (typeof window !== 'undefined') {
    window.GameAPI = GameAPI;
}
