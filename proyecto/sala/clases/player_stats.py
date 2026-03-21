"""
Estadísticas del jugador - versión simplificada
"""

class PlayerStats:
    @staticmethod
    def calculate_initial_stats(clase):
        """
        Calcula estadísticas iniciales basadas en la clase
        """
        return {'vida_maxima': 100, 'armadura': 10}