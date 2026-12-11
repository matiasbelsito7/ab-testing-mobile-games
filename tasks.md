# tasks.md — Plan de Tareas por Fases

> Cada tarea incluye **ID**, **dependencias**, **estimación** y **criterio de aceptación**.
> Marcar `[x]` solo cuando se cumple el criterio y el Definition of Done de `constitution.md`.

---

## F0 — Bootstrap del proyecto

- [x] **F0-1** Crear estructura de carpetas (`src/abtest/`, `app/`, `notebooks/`, `data/raw/`, `data/processed/`, `reports/figures/`, `tests/`, `scripts/`).
  - Deps: — · Est: 0.5h · **Aceptación:** árbol coincide con `AGENTS.md`.
- [x] **F0-2** Crear documentos base (`specs.md`, `constitution.md`, `AGENTS.md`, `tasks.md`, `README.md`).
  - Deps: — · Est: 1h · **Aceptación:** los 5 documentos existen y son coherentes entre sí.
- [x] **F0-3** Configurar tooling: `pyproject.toml`, `requirements.txt`, `.gitignore`, `.env.example`.
  - Deps: F0-1 · Est: 0.5h · **Aceptación:** `ruff` y `pytest` configurados; `data/` y `.venv` ignorados.
- [x] **F0-4** `Makefile` + script de setup (PowerShell) con atajos (`setup`, `lint`, `format`, `test`, `app`, `notebook`).
  - Deps: F0-3 · Est: 0.5h · **Aceptación:** `make setup` instala deps y `make lint` corre.
- [ ] **F0-5** Inicializar git y primer commit.
  - Deps: F0-1..F0-4 · Est: 0.5h · **Aceptación:** repo limpio, sin datos ni secretos trackeados.

---

## F1 — Datos y validación

- [ ] **F1-1** Obtener dataset: instrucción de descarga Kaggle + colocar `cookie_cats.csv` en `data/raw/`.
  - Deps: F0 · Est: 0.5h · **Aceptación:** archivo presente; checksum/tamaño documentado en README o nota.
- [ ] **F1-2** Módulo `src/abtest/data.py`: carga del CSV y validación de esquema (columnas, tipos, nulos, dominio `version`, rango `sum_gamerounds`, unicidad `userid`).
  - Deps: F1-1 · Est: 2h · **Aceptación:** función `load_and_validate()` devuelve DataFrame válido o falla con error claro.
- [ ] **F1-3** Tests de validación de datos (`tests/test_data.py`) con fixtures sintéticas.
  - Deps: F1-2 · Est: 1h · **Aceptación:** tests cubren caso válido y fallos (duplicado, versión inválida, nulo, negativo).
- [ ] **F1-4** Resumen de calidad de datos (conteos por variante, nulos, duplicados, rangos) exportable.
  - Deps: F1-2 · Est: 0.5h · **Aceptación:** resumen reproducible desde código.

---

## F2 — Diseño experimental y EDA

- [ ] **F2-1** Documento de diseño en `reports/experiment_design.md`: hipótesis H0/H1, métrica primaria/secundarias/guardrails, α/potencia/MDE, regla de decisión.
  - Deps: F1 · Est: 1.5h · **Aceptación:** diseño escrito antes de interpretar resultados de D7.
- [ ] **F2-2** Cálculo de MDE / potencia (función en `src/abtest/stats.py` + test).
  - Deps: F0-3 · Est: 1h · **Aceptación:** función devuelve MDE dado n por grupo, α y potencia; testeada.
- [ ] **F2-3** Notebook `01_eda.ipynb`: distribuciones, skew de `sum_gamerounds`, balance de grupos, retenciones observadas.
  - Deps: F1-2 · Est: 2h · **Aceptación:** notebook corre de punta a punta; incluye conclusiones.
- [ ] **F2-4** Chequeo SRM (chi-cuadrado) en `src/abtest/stats.py` + test + resultado en notebook.
  - Deps: F1-2 · Est: 1h · **Aceptación:** función `check_srm()` reporta observado/esperado, chi², p-valor y pass/fail.

---

## F3 — Análisis estadístico

- [ ] **F3-1** Test de proporciones para `retention_7` (primaria) y `retention_1`: z-test, diferencia absoluta/relativa, IC 95%.
  - Deps: F2-4 · Est: 2h · **Aceptación:** función reutilizable en `src/abtest/stats.py` con tests; resultado en `02_ab_test.ipynb`.
- [ ] **F3-2** Análisis de `sum_gamerounds`: bootstrap de diferencia de medias/medianas (o Mann–Whitney) + IC.
  - Deps: F2-3 · Est: 1.5h · **Aceptación:** método robusto justificado por skew; semilla fija; testeado.
- [ ] **F3-3** Análisis bayesiano D7 (Beta-Binomial): probabilidad de que `gate_30` > `gate_40` y distribución del uplift.
  - Deps: F3-1 · Est: 2h · **Aceptación:** resultado reproducible (seed) y explicado en lenguaje de negocio.
- [ ] **F3-4** Segmentación por intensidad de juego (bins predefinidos de `sum_gamerounds`) y efecto por segmento.
  - Deps: F3-1 · Est: 1.5h · **Aceptación:** tabla/figura por segmento; advertencia sobre naturaleza exploratoria.
- [ ] **F3-5** Análisis de sensibilidad: excluir outlier extremo de `sum_gamerounds` y verificar que la conclusión de D7 no cambia.
  - Deps: F3-1 · Est: 1h · **Aceptación:** comparación antes/después documentada.
- [ ] **F3-6** Notebook `02_ab_test.ipynb` integra F3-1..F3-5 con narrativa y conclusión.
  - Deps: F3-1..F3-5 · Est: 1h · **Aceptación:** corre de punta a punta; conclusión alineada al memo.

---

## F4 — Dashboard Streamlit

- [ ] **F4-1** Estructura base de `app/streamlit_app.py` (carga de datos, layout, sidebar).
  - Deps: F1-2 · Est: 1h · **Aceptación:** `streamlit run app/streamlit_app.py` levanta sin errores.
- [ ] **F4-2** KPIs y resultados del test: tamaño de muestra, SRM, D1/D7 con IC, veredicto.
  - Deps: F4-1, F3-1, F2-4 · Est: 2h · **Aceptación:** valores coinciden con el notebook.
- [ ] **F4-3** Gráficos: retención por variante, distribución de rondas (con opción log/recorte), efecto por segmento.
  - Deps: F4-1, F3-4 · Est: 1.5h · **Aceptación:** gráficos interactivos y legibles.
- [ ] **F4-4** Filtros interactivos (segmento de intensidad / rango de rondas) y panel de recomendación.
  - Deps: F4-2, F4-3 · Est: 1h · **Aceptación:** filtros actualizan métricas; panel muestra recomendación y caveats.

---

## F5 — Comunicación y cierre

- [ ] **F5-1** Figuras finales en `reports/figures/` (retención, distribución, bayesiano/efecto).
  - Deps: F3 · Est: 1h · **Aceptación:** figuras regenerables desde código/notebook.
- [ ] **F5-2** `reports/decision_memo.md`: contexto → hipótesis → método → resultados → recomendación → riesgos.
  - Deps: F3, F5-1 · Est: 1.5h · **Aceptación:** memo de 1 página, autocontenido, con números clave.
- [ ] **F5-3** README completo (problema, datos, método, hallazgos, cómo ejecutar, screenshot del dashboard).
  - Deps: F4, F5-2 · Est: 1.5h · **Aceptación:** un reclutador entiende el proyecto sin abrir código.
- [ ] **F5-4** Revisión final DoD: `make lint` + `make test` en verde, reproducibilidad desde cero.
  - Deps: F0..F5-3 · Est: 0.5h · **Aceptación:** checklist de `constitution.md` completo.
- [ ] **F5-5** Publicar en GitHub.
  - Deps: F5-4 · Est: 0.5h · **Aceptación:** repo público accesible, sin datos ni secretos.

---

## Resumen de estimación

| Fase | Horas aprox. |
|------|--------------|
| F0 Bootstrap | 3 |
| F1 Datos y validación | 4 |
| F2 Diseño y EDA | 5.5 |
| F3 Análisis estadístico | 9 |
| F4 Dashboard Streamlit | 5.5 |
| F5 Comunicación y cierre | 5 |
| **Total** | **~32 h** |

> Nota: estimación deliberadamente menor que Olist DW (~72 h). La mayor parte del valor está en F2–F3 (rigor) y F5 (comunicación).

---

## Backlog (opcional / siguiente iteración)

- [ ] **B-1** Test de potencia por simulación (Monte Carlo) además del cálculo analítico.
- [ ] **B-2** Corrección por múltiples comparaciones (Bonferroni/FDR) si se amplían métricas.
- [ ] **B-3** Exportar memo a PDF automático.
- [ ] **B-4** Deploy de Streamlit Community Cloud (solo si el dataset se incluye de forma permitida o se carga por upload).
- [ ] **B-5** Añadir intervalo de confianza bayesiano (HDI) y gráfico de posterior.
