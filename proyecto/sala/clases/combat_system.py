"""
Sistema de combate simplificado
"""

class CombatSystem:
    @staticmethod
    def calculate_damage(dano_base, sala):
        """
        Calcula el daño final aplicando protección del territorio
        """
        # Versión simplificada - solo devuelve el daño base
        return dano_base, 0
    
    @staticmethod
    def calculate_healing(vida_actual, vida_maxima, curacion):
        """
        Calcula la curación final
        """
        nueva_vida = min(vida_actual + curacion, vida_maxima)
        curacion_efectiva = nueva_vida - vida_actual
        return nueva_vida, curacion_efectiva