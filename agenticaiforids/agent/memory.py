"""Memoria del agente: estadísticas por tipo de ataque, característica y acción."""


class AgentMemory:
    """Acumula la experiencia obtenida durante los intentos de evasión."""

    def __init__(self):
        self.stats = {}

    def remember(self, attack_type, feature, action, reward):
        """Registra el resultado de una acción y actualiza sus estadísticas."""
        entry = self.stats.setdefault(
            (attack_type, feature, action),
            {
                "count": 0,
                "successes": 0,
                "failures": 0,
                "total_reward": 0.0,
                "avg_reward": 0.0,
                "success_rate": 0.0,
                "selection_score": 0.0,
            },
        )

        entry["count"] += 1
        entry["total_reward"] += reward
        entry["successes" if reward > 0 else "failures"] += 1

        entry["avg_reward"] = entry["total_reward"] / entry["count"]
        entry["success_rate"] = entry["successes"] / entry["count"]
        entry["selection_score"] = entry["avg_reward"] * (0.5 + entry["success_rate"])

    def best_action(self, attack_type):
        """Devuelve (puntuación, característica, acción) o None si no hay datos."""
        candidates = [
            (entry["selection_score"], feature, action)
            for (known_attack, feature, action), entry in self.stats.items()
            if known_attack == attack_type
        ]
        return max(candidates, default=None)

    def summary(self):
        """Devuelve todas las estadísticas almacenadas."""
        return self.stats

    def reset(self):
        """Olvida toda la experiencia."""
        self.stats = {}
