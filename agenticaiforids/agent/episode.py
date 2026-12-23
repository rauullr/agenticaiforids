"""Ejecución de un episodio de evasión con el agente adaptativo."""


class EpisodeRunner:
    """Modifica una muestra paso a paso hasta evadir o agotar el presupuesto."""

    def __init__(self, agent, max_steps=20, threshold=0.50):
        self.agent = agent
        self.max_steps = max_steps
        self.threshold = threshold

    def run(self, sample, attack_type):
        """Ejecuta un episodio y devuelve su resultado y su trayectoria."""
        current = sample.copy()
        score = self.agent.observe(current)
        trajectory = []

        for step in range(self.max_steps):
            feature, action = self.agent.choose_action(attack_type)
            candidate = self.agent.act(current, feature, action)

            new_score = self.agent.observe(candidate)
            reward = self.agent.evaluate(score, new_score)
            self.agent.learn(attack_type, feature, action, reward)

            # Solo se conservan las modificaciones que reducen P(Attack).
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

        self.agent.decay_epsilon()

        return {
            "success": score < self.threshold,
            "final_score": score,
            "steps": len(trajectory),
            "trajectory": trajectory,
        }
