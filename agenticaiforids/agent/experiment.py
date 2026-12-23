"""Campañas de evasión: selección de muestras, ejecución y métricas."""

import pandas as pd


class ExperimentManager:
    """Ejecuta un método de evasión sobre varias familias de ataque."""

    def __init__(self, runner, max_samples_per_attack=100, random_state=42):
        self.runner = runner
        self.max_samples_per_attack = max_samples_per_attack
        self.random_state = random_state

    def select_samples(self, X, metadata, attack_types):
        """Toma hasta `max_samples_per_attack` muestras de cada familia."""
        selected_X = []
        selected_metadata = []

        for attack_type in attack_types:
            X_attack = X.loc[metadata["Attack_Type"] == attack_type]
            n = min(self.max_samples_per_attack, len(X_attack))
            X_sampled = X_attack.sample(n=n, random_state=self.random_state)

            selected_X.append(X_sampled)
            selected_metadata.append(metadata.loc[X_sampled.index])

        return pd.concat(selected_X), pd.concat(selected_metadata)

    def run_campaign(self, X, metadata, attack_types):
        """Ejecuta un episodio por muestra y devuelve una fila por episodio."""
        X_selected, metadata_selected = self.select_samples(X, metadata, attack_types)
        results = []

        for idx, sample in X_selected.iterrows():
            attack_type = metadata_selected.loc[idx, "Attack_Type"]
            initial_score = self._initial_score(sample)
            result = self.runner.run(sample, attack_type)

            results.append(
                {
                    "index": idx,
                    "attack_type": attack_type,
                    "initial_score": initial_score,
                    "final_score": result["final_score"],
                    "success": result["success"],
                    "steps": result["steps"],
                    "trajectory": result["trajectory"],
                }
            )

        return pd.DataFrame(results)

    def summarize(self, results):
        """Agrega las métricas por familia, incluida la tasa de evasión (ASR)."""
        summary = results.groupby("attack_type").agg(
            samples=("success", "size"),
            successes=("success", "sum"),
            mean_initial_score=("initial_score", "mean"),
            mean_final_score=("final_score", "mean"),
            mean_steps=("steps", "mean"),
        )
        summary["ASR"] = summary["successes"] / summary["samples"]
        summary["mean_score_reduction"] = (
            summary["mean_initial_score"] - summary["mean_final_score"]
        )
        return summary.sort_values("ASR", ascending=False)

    def _initial_score(self, sample):
        # EpisodeRunner consulta a través del agente; HeuristicAttack, del entorno.
        if hasattr(self.runner, "agent"):
            return self.runner.agent.observe(sample)
        return self.runner.env.score(sample)
