"""Entorno del agente: el IDS con el que interactúa el atacante."""

import numpy as np


class AttackEnvironment:
    """Expone el clasificador como una caja negra que devuelve P(Attack)."""

    def __init__(self, model):
        self.model = model

    def score(self, sample):
        """Devuelve la probabilidad de ataque asignada por el IDS."""
        return self.model.predict_proba(self._to_row(sample))[0][1]

    def predict(self, sample):
        """Devuelve la clase predicha: 0 (benigno) o 1 (ataque)."""
        return self.model.predict(self._to_row(sample))[0]

    def reward(self, before, after):
        """Recompensa: reducción de P(Attack) lograda por una acción."""
        return before - after

    def is_evasion(self, score, threshold=0.5):
        """Indica si la puntuación queda por debajo del umbral de detección."""
        return score < threshold

    @staticmethod
    def _to_row(sample):
        # El modelo recibe un array: el orden de las columnas debe ser el del
        # entrenamiento, porque no se comprueban los nombres.
        return np.array(sample).reshape(1, -1)
