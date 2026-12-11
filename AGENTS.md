# AGENTS.md — Guía para agentes IA

Instrucciones para agentes (y humanos) que trabajen en este repositorio.
**Lee primero `specs.md` y `constitution.md`.** La constitución prevalece.

---

## 1. Resumen del proyecto

Análisis A/B del dataset **Cookie Cats** (mobile game): se evalúa si mover la
puerta (*gate*) del nivel 30 al 40 afecta la retención de jugadores. Incluye
validación de datos, análisis estadístico (frecuentista + bayesiano),
dashboard **Streamlit** y un memo de decisión de negocio.

---

## 2. Mapa del repositorio

```
.
├── specs.md                  # Especificación funcional y estadística
├── constitution.md           # Reglas de ingeniería y rigor (obligatorias)
├── AGENTS.md                 # Este archivo
├── tasks.md                  # Plan de tareas por fases
├── README.md                 # Presentación del proyecto
├── pyproject.toml            # Deps + config ruff/pytest
├── requirements.txt          # Dependencias Python
├── Makefile                  # Atajos de comandos
├── .env.example              # Variables de entorno (si aplica)
├── data/
│   ├── raw/                  # cookie_cats.csv (gitignored)
│   └── processed/            # Salidas intermedias (gitignored)
├── notebooks/
│   ├── 01_eda.ipynb          # Exploración y calidad
│   └── 02_ab_test.ipynb      # Análisis del experimento
├── src/
│   └── abtest/               # Lógica reutilizable (stats, checks, plots)
│       ├── __init__.py
│       ├── data.py           # Carga y validación
│       ├── stats.py          # Tests, IC, bootstrap, bayesiano
│       └── viz.py            # Gráficos
├── app/
│   └── streamlit_app.py      # Dashboard interactivo (importa de src/abtest)
├── reports/
│   ├── decision_memo.md      # Recomendación ship/no-ship (1 página)
│   └── figures/              # Gráficos exportados
└── tests/                    # Tests pytest de src/abtest
```

---

## 3. Comandos esenciales

| Acción | Comando |
|--------|---------|
| Crear entorno e instalar | `make setup` |
| Lint | `make lint` |
| Formatear | `make format` |
| Tests | `make test` |
| Ejecutar app | `make app` (o `streamlit run app/streamlit_app.py`) |
| Lanzar Jupyter | `make notebook` |

> En Windows sin `make`, usar los scripts equivalentes en `scripts/` o los comandos directos.

---

## 4. Convenciones (resumen)

- Python: ruff, type hints en `src/`, logging (no `print`).
- Lógica estadística en `src/abtest/`; notebooks y app solo consumen esas funciones.
- Métrica primaria: `retention_7`. No cambiarla post-hoc.
- Análisis aleatorio con semilla fija (`RANDOM_SEED`).
- Columnas/variables en `snake_case`.

---

## 5. Reglas Do / Don't

### DO
- ✅ Leer `tasks.md` y trabajar una tarea a la vez.
- ✅ Ejecutar `make lint` y `make test` antes de dar algo por terminado.
- ✅ Declarar hipótesis y métrica primaria antes de interpretar resultados.
- ✅ Reportar efecto + IC + p-valor (no solo p-valor).
- ✅ Documentar outliers y decisiones de limpieza.
- ✅ Mantener la app Streamlit consistente con los resultados del notebook.

### DON'T
- ❌ No commitear `data/`, `.env`, `__pycache__/`, `.venv/`.
- ❌ No cambiar la métrica primaria después de ver resultados (HARKing).
- ❌ No borrar outliers en silencio; documentar y hacer análisis de sensibilidad.
- ❌ No duplicar fórmulas estadísticas en la UI (importar de `src/abtest/`).
- ❌ No concluir "sin efecto" solo porque p > 0.05; reportar potencia/MDE.
- ❌ No introducir librerías nuevas sin justificarlo y fijar versión.

---

## 6. Flujo de trabajo para una tarea

1. Lee la tarea en `tasks.md` (ID, dependencia, criterio de aceptación).
2. Verifica que sus dependencias están completas.
3. Implementa el cambio en la capa correspondiente (`src/` → `tests/` → `notebooks/`/`app/`).
4. Añade/actualiza tests y documentación.
5. Ejecuta `make lint` y `make test`.
6. Marca la tarea como completada en `tasks.md` y resume el resultado.

---

## 7. Verificación rápida

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ruff check .
pytest -q
streamlit run app/streamlit_app.py
```

Criterio de éxito global: tests en verde, memo de decisión escrito, y dashboard
Streamlit mostrando métricas consistentes con el análisis.
