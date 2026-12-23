"""Agente adaptativo con política epsilon-greedy y memoria de recompensas."""

import random

from agent.actions import perform_action


class AdaptiveAgent:
    """Explora al principio y explota de forma progresiva lo aprendido."""

    def __init__(
        self,
        environment,
        memory,
        actions,
        epsilon=0.30,
        min_epsilon=0.05,
        epsilon_decay=0.995,
    ):
        self.env = environment
        self.memory = memory
        self.actions = actions
        self.epsilon = epsilon
        self.min_epsilon = min_epsilon
        self.epsilon_decay = epsilon_decay

    def observe(self, sample):
        """Consulta al IDS la probabilidad de ataque de la muestra."""
        return self.env.score(sample)

    def choose_action(self, attack_type):
        """Elige una acción al azar (exploración) o la mejor conocida."""
        if random.random() < self.epsilon:
            return self._random_action()

        best = self.memory.best_action(attack_type)
        if best is None:
            return self._random_action()

        _, feature, action = best
        return feature, action

    def act(self, sample, feature, action):
        """Aplica la acción y devuelve la muestra candidata."""
        return perform_action(sample, feature, action)

    def evaluate(self, before, after):
        """Calcula la recompensa de pasar de una puntuación a otra."""
        return self.env.reward(before, after)

    def learn(self, attack_type, feature, action, reward):
        """Guarda en memoria el resultado de la acción."""
        self.memory.remember(attack_type, feature, action, reward)

    def decay_epsilon(self):
        """Reduce la exploración sin bajar del mínimo configurado."""
        self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)

    def _random_action(self):
        feature = random.choice(list(self.actions.keys()))
        return feature, random.choice(self.actions[feature])
