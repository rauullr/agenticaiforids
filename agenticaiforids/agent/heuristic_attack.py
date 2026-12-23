"""Ataque heurístico no adaptativo, usado como referencia de comparación."""

from agent.actions import perform_action


class HeuristicAttack:
    """Recorre una secuencia fija de acciones y conserva solo las mejoras."""

    def __init__(self, environment, action_sequence, max_steps=50, threshold=0.50):
        self.env = environment
        self.action_sequence = action_sequence
        self.max_steps = max_steps
        self.threshold = threshold

    def run(self, sample, attack_type=None):
        """Ejecuta un episodio y devuelve su resultado y su trayectoria.

        `attack_type` no se usa: se acepta para compartir la interfaz de
        `EpisodeRunner`.
        """
        current = sample.copy()
        score = self.env.score(current)
        trajectory = []

        for step in range(self.max_steps):
            feature, action = self.action_sequence[step % len(self.action_sequence)]
            candidate = perform_action(current, feature, action)

            new_score = self.env.score(candidate)
            reward = score - new_score

            accepted = bool(new_score < score)
            if accepted:
                current = candidate
                score = new_score

            trajectory.append(
                {
                    "step": step,
                    "feature": feature,
                    "action": action,
                    "score": score,
                    "reward": reward,
                    "accepted": accepted,
                }
            )

            if score < self.threshold:
                break

        return {
            "success": score < self.threshold,
            "final_score": score,
            "steps": len(trajectory),
            "trajectory": trajectory,
        }
