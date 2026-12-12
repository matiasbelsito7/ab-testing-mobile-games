# Cookie Cats A/B Test — Mobile Games

Análisis de experimento A/B sobre **Cookie Cats** para decidir si mover la primera puerta (*gate*) del nivel 30 al 40 afecta la retención de jugadores.

**Decisión:** **NO-SHIP** — mantener `gate_30`. Gate 40 redujo la retención D7 en **-0.82 pp** (IC 95% [-1.33, -0.31], p=0.00155).

## Resultado clave

| Variante | D7 (primaria) | D1 | N |
|---|---:|---:|---:|
| gate_30 (control) | 19.02% | 44.82% | 44,700 |
| gate_40 (tratamiento) | 18.20% | 44.23% | 45,489 |

- **D7:** gate_40 peor que gate_30 (+0.82 pp a favor de gate_30, p=0.00155).
- **Bayesiano:** P(gate_30 > gate_40 | datos) = 99.92%.
- **Rondas:** sin uplift robusto para gate_40 (cola larga/outlier).
- **Sensibilidad:** conclusión estable excluyendo outlier y p99.

![Efecto D7](reports/figures/d7_effect_ci.png)

## Pregunta de negocio

¿Mover la puerta del nivel 30 al 40 mejora o daña la retención D7 (y el engagement) de los jugadores nuevos?

## Dataset

**Mobile Games A/B Testing – Cookie Cats** (Kaggle). Archivo: `data/raw/cookie_cats.csv` (no versionado).

Descarga:

```powershell
.\scripts\download_data.ps1
```

Fuente: Kaggle *Mobile Games A/B Testing - Cookie Cats* (también disponible vía mirror público usado por el script).

| Columna | Descripción |
|---------|-------------|
| `userid` | Identificador único del jugador |
| `version` | `gate_30` (control) / `gate_40` (tratamiento) |
| `sum_gamerounds` | Rondas jugadas en los primeros 14 días |
| `retention_1` | Retención día 1 (bool) |
| `retention_7` | Retención día 7 (bool, métrica primaria) |

## Metodología

- **Diseño:** hipótesis/métrica primaria preregistradas en `reports/experiment_design.md` (α=0.05, potencia 80%, MDE post-hoc ~0.73 pp).
- **Validez:** validación de esquema + chequeo SRM (chi²=6.90, p=0.00861; alerta documentada por desbalance pequeño).
- **Inferencia:** z-test de proporciones (D1/D7), IC 95%, efecto absoluto/relativo.
- **Robustez:** Mann–Whitney + bootstrap para `sum_gamerounds` (skew/outlier).
- **Bayesiano:** Beta-Binomial (P(gate_30>gate_40)=99.92%).
- **Segmentación (exploratoria):** bins por intensidad de juego; sensibilidad excluyendo outlier/p99.

## Estructura

```text
.
├── specs.md                  # Especificación
├── constitution.md           # Reglas de ingeniería/estadística
├── AGENTS.md                 # Guía para agentes/colaboradores
├── tasks.md                  # Plan por fases
├── src/abtest/               # Lógica de carga, stats y gráficos
├── notebooks/                # EDA y análisis
├── app/streamlit_app.py      # Dashboard interactivo
├── reports/                  # Memo de decisión y figuras
└── tests/                    # Tests pytest
```

## Cómo ejecutar

Requisitos: Python 3.11+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```powershell
# Datos
.\scripts\download_data.ps1

# Calidad
ruff check .
ruff format --check .
pytest -q

# Dashboard
streamlit run app/streamlit_app.py
```

## Hallazgos

- Gate 40 **no mejora** D7; la empeora de forma significativa.
- D1 va en la misma dirección pero no es concluyente.
- No hay señal robusta de mayor engagement en rondas.
- El daño se concentra en usuarios de 11–100 rondas (exploratorio).
- Recomendación: **no ship** y revisar SRM/instrumentación antes del próximo experimento.

## Documentación

- [`specs.md`](./specs.md) — especificación y métricas.
- [`constitution.md`](./constitution.md) — principios de ingeniería y rigor estadístico.
- [`AGENTS.md`](./AGENTS.md) — guía de trabajo.
- [`tasks.md`](./tasks.md) — plan de tareas.
- [`reports/decision_memo.md`](./reports/decision_memo.md) — recomendación de negocio.
- [`reports/experiment_design.md`](./reports/experiment_design.md) — diseño experimental.

## Licencia

Uso educativo / portfolio. Datos: Cookie Cats (Kaggle, Tactile Entertainment).
