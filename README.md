# Cookie Cats A/B Testing

Análisis de experimento A/B sobre el juego móvil **Cookie Cats** para decidir si mover la primera puerta (*gate*) del nivel 30 al 40 afecta la retención de jugadores.

> **Estado:** bootstrap (F0). Ver `tasks.md` para el plan.

## Pregunta de negocio

¿Mover la puerta del nivel 30 al 40 mejora o daña la retención D7 (y el engagement) de los jugadores nuevos?

## Dataset

**Mobile Games A/B Testing – Cookie Cats** (Kaggle). Archivo: `data/raw/cookie_cats.csv` (no versionado).

| Columna | Descripción |
|---------|-------------|
| `userid` | Identificador único del jugador |
| `version` | `gate_30` (control) / `gate_40` (tratamiento) |
| `sum_gamerounds` | Rondas jugadas en los primeros 14 días |
| `retention_1` | Retención día 1 (bool) |
| `retention_7` | Retención día 7 (bool, métrica primaria) |

## Estructura

```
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
# Calidad
ruff check .
ruff format --check .
pytest -q

# Dashboard
streamlit run app/streamlit_app.py
```

## Documentación

- [`specs.md`](./specs.md) — especificación y métricas.
- [`constitution.md`](./constitution.md) — principios de ingeniería y rigor estadístico.
- [`AGENTS.md`](./AGENTS.md) — guía de trabajo.
- [`tasks.md`](./tasks.md) — plan de tareas.
- [`reports/decision_memo.md`](./reports/decision_memo.md) — recomendación (cuando esté disponible).

## Licencia

Uso educativo / portfolio. Datos: Cookie Cats (Kaggle, Tactile Entertainment).
