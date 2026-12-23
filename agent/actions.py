"""Acciones permitidas sobre las características de un flujo de red.

Define el espacio de acciones (5 características x 6 transformaciones = 30
combinaciones), su aplicación y las correcciones numéricas posteriores.
"""

FACTORS = [0.80, 0.90, 0.95, 1.05, 1.10, 1.20]
INCREMENTS = [-3, -2, -1, 1, 2, 3]

ALLOWED_ACTIONS = {
    "Flow Duration": FACTORS,
    "Total Fwd Packets": INCREMENTS,
    "Total Backward Packets": INCREMENTS,
    "Total Length of Fwd Packets": FACTORS,
    "Total Length of Bwd Packets": FACTORS,
}

# Características cuya acción es un factor; en el resto es un incremento.
MULTIPLICATIVE_FEATURES = {
    "Flow Duration",
    "Total Length of Fwd Packets",
    "Total Length of Bwd Packets",
}

INTEGER_FEATURES = ["Total Fwd Packets", "Total Backward Packets"]


def apply_action(sample, feature, action):
    """Aplica una acción sobre una copia de la muestra."""
    candidate = sample.copy()

    if feature in MULTIPLICATIVE_FEATURES:
        candidate[feature] *= action
    else:
        candidate[feature] += action

    return candidate


def validate_sample(sample):
    """Recorta los valores negativos a cero y redondea los recuentos.

    El recorte afecta a todo el vector. No se recalculan las características
    derivadas ni se garantiza que el flujo sea reproducible en una red real.
    """
    sample = sample.clip(lower=0)

    for feature in INTEGER_FEATURES:
        if feature in sample:
            sample[feature] = int(round(sample[feature]))

    return sample


def perform_action(sample, feature, action):
    """Aplica una acción y devuelve la muestra candidata ya corregida."""
    return validate_sample(apply_action(sample, feature, action))
