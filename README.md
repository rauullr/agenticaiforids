# Evasión adaptativa de sistemas IDS mediante agentes de IA

![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![scikit-learn 1.9](https://img.shields.io/badge/scikit--learn-1.9-F7931E?logo=scikitlearn&logoColor=white)

Código del Trabajo Fin de Máster *Piloto experimental para la evaluación de la robustez de sistemas IDS frente a ataques de evasión adaptativos mediante agentes de IA*.

**Raúl Liébanas Ramón** · Máster Universitario en Ciberseguridad, UNIR · Septiembre de 2026
Director: Dr. Sergio Mauricio Martínez Monterrubio

## Qué hace

Un IDS basado en aprendizaje automático puede acertar casi siempre con tráfico normal y aun así fallar ante alguien que lo engaña a propósito. Este piloto mide cuánto resiste un Random Forest entrenado con CIC-IDS2017 cuando se modifican flujos maliciosos que ya detectaba.

Se comparan dos métodos sobre las mismas 200 muestras:

- **Heurístico informado:** recorre una secuencia fija de nueve acciones.
- **Agente adaptativo:** elige entre 30 acciones con una política *epsilon-greedy* y recuerda cuáles funcionaron con cada familia de ataque.

```mermaid
flowchart TB
    A[Flujo malicioso<br>detectado] --> B[Elegir acción]
    B --> C[Modificar una<br>característica]
    C --> D[Consultar al IDS]
    D --> E{¿Baja<br>P-Attack?}
    E -- Sí --> F[Conservar cambio]
    E -- No --> G[Descartar cambio]
    F --> H{¿P-Attack < 0,5<br>o 50 pasos?}
    G --> H
    H -- No --> B
    H -- Sí --> I[Fin del episodio]
    D -. recompensa .-> M[(Memoria<br>del agente)]
    M -. mejor acción .-> B
```

La memoria solo la usa el agente adaptativo.

## Resultados

Sin ataques, el IDS alcanza un F1 de 0,9957 y un recall del 99,50 % en el conjunto de prueba.

| Método | Evasiones | Tasa de evasión | Reducción media de P(Attack) | Consultas medias |
|---|---:|---:|---:|---:|
| Heurístico informado | 27 / 200 | **13,5 %** | 0,315 | 45,4 |
| Agente adaptativo | 23 / 200 | 11,5 % | 0,306 | 47,8 |

![Tasa de evasión por familia de ataque](results/figures/evasion_por_ataque.png)

- En esta campaña, **el agente adaptativo no superó al heurístico**.
- DDoS fue la familia más vulnerable; PortScan apenas se vio afectada.
- Las evasiones son casos candidatos para que un equipo defensivo (Blue Team) los investigue.

## Limitaciones

- **Espacio de características:** se modifican valores numéricos, no paquetes. No se ha comprobado que los flujos sean reproducibles en una red real ni que el ataque siga funcionando.
- **Solapamiento de muestras:** las 80 muestras usadas para preparar la memoria del agente están también entre las 200 evaluadas. Sus resultados no miden la generalización a muestras nuevas.
- **Una sola campaña:** no se ha estimado la variabilidad entre semillas, así que la diferencia entre métodos es descriptiva.
- **Dataset:** CIC-IDS2017 tiene problemas de construcción documentados que una limpieza básica no corrige.

## Estructura

```text
agent/                  Entorno, agente, memoria, heurístico y campañas
notebooks/
  01 … 04               Datos, entrenamiento del IDS y selección de muestras
  Evaluacion.ipynb      Campaña final, tablas y gráficas
  exploracion/          Prototipos y campañas preliminares
results/
  final/                Resultados de la campaña final
  figures/              Gráficas de la campaña final
  preliminar/           Resultados de versiones anteriores del agente
```

## Instalación

Requiere Python 3.13.

```bash
git clone https://github.com/rauullr/agenticaiforids.git
cd agenticaiforids
python -m venv .venv
.venv\Scripts\activate          # Linux y macOS: source .venv/bin/activate
pip install -r requirements.txt
jupyter lab
```

## Uso

**Ver los resultados.** `notebooks/Evaluacion.ipynb` funciona sin descargar nada más: carga los episodios guardados y recalcula tablas y gráficas.

**Reproducir el proceso completo:**

1. Descarga `MachineLearningCSV.zip` desde la [página de CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) y descomprime los ocho CSV en `data/raw/`.
2. Ejecuta en orden los notebooks 01 a 04. Generan el dataset limpio, el modelo y las muestras, que no se incluyen por su tamaño.
3. En `Evaluacion.ipynb`, cambia `EJECUTAR_CAMPANA` a `True`. La salida se guarda en `results/reproduccion/`.

Al repetir la campaña, las cifras del agente pueden variar: en la original no se reinició la semilla aleatoria justo antes de evaluarlo.

## Referencias

- Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). *Toward generating a new intrusion detection dataset and intrusion traffic characterization*. ICISSP.
- Engelen, G., Rimmer, V., & Joosen, W. (2021). *Troubleshooting an intrusion detection dataset: the CICIDS2017 case study*. IEEE SPW.

## Uso responsable

Proyecto académico con fines defensivos. Trabaja sobre un dataset público y no genera ni envía tráfico de red.
