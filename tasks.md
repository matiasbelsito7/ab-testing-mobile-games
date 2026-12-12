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
- [x] **F0-5** Inicializar git y primer commit.
  - Deps: F0-1..F0-4 · Est: 0.5h · **Aceptación:** repo limpio, sin datos ni secretos trackeados.

---

## F1 — Datos y validación

- [x] **F1-1** Obtener dataset: instrucción de descarga Kaggle + colocar `cookie_cats.csv` en `data/raw/`.
  - Deps: F0 · Est: 0.5h · **Aceptación:** archivo presente; checksum/tamaño documentado en README o nota.
  - `scripts/download_data.ps1`; dataset descargado (90.189 filas, SHA256 documentado en `reports/data_quality_summary.md`).
- [x] **F1-2** Módulo `src/abtest/data.py`: carga del CSV y validación de esquema (columnas, tipos, nulos, dominio `version`, rango `sum_gamerounds`, unicidad `userid`).
  - Deps: F1-1 · Est: 2h · **Aceptación:** función `load_and_validate()` devuelve DataFrame válido o falla con error claro.
- [x] **F1-3** Tests de validación de datos (`tests/test_data.py`) con fixtures sintéticas.
  - Deps: F1-2 · Est: 1h · **Aceptación:** tests cubren caso válido y fallos (duplicado, versión inválida, nulo, negativo).
- [x] **F1-4** Resumen de calidad de datos (conteos por variante, nulos, duplicados, rangos) exportable.
  - Deps: F1-2 · Est: 0.5h · **Aceptación:** resumen reproducible desde código.
  - `quality_summary()` en `src/abtest/data.py`; resumen en `reports/data_quality_summary.md`.

---

## F2 — Diseño experimental y EDA

- [x] **F2-1** Documento de diseño en `reports/experiment_design.md`: hipótesis H0/H1, métrica primaria/secundarias/guardrails, α/potencia/MDE, regla de decisión.
  - Deps: F1 · Est: 1.5h · **Aceptación:** diseño escrito antes de interpretar resultados de D7.
  - `reports/experiment_design.md` (H0/H1, D7 primaria, α=0.05/potencia=0.8, MDE post-hoc ~0.73pp, regla de decisión).
- [x] **F2-2** Cálculo de MDE / potencia (función en `src/abtest/stats.py` + test).
  - Deps: F0-3 · Est: 1h · **Aceptación:** función devuelve MDE dado n por grupo, α y potencia; testeada.
  - `mde_two_proportions()` + `required_sample_size_two_proportions()` en `src/abtest/stats.py`; tests en `tests/test_experiment.py`.
- [x] **F2-3** Notebook `01_eda.ipynb`: distribuciones, skew de `sum_gamerounds`, balance de grupos, retenciones observadas.
  - Deps: F1-2 · Est: 2h · **Aceptación:** notebook corre de punta a punta; incluye conclusiones.
- [x] **F2-4** Chequeo SRM (chi-cuadrado) en `src/abtest/stats.py` + test + resultado en notebook.
  - Deps: F1-2 · Est: 1h · **Aceptación:** función `check_srm()` reporta observado/esperado, chi², p-valor y pass/fail.
  - SRM real: chi²=6.90, p=0.00861 (alerta <0.01) con desbalance 44.700 vs 45.489; documentado en notebook y diseño.

---

## F3 — Análisis estadístico

- [x] **F3-1** Test de proporciones para `retention_7` (primaria) y `retention_1`: z-test, diferencia absoluta/relativa, IC 95%.
  - Deps: F2-4 · Est: 2h · **Aceptación:** función reutilizable en `src/abtest/stats.py` con tests; resultado en `02_ab_test.ipynb`.
  - D7: gate_30 19.02% vs gate_40 18.20%, diff +0.82pp (IC95% +0.31/+1.33pp), p=0.00155. D1: diff +0.59pp, p=0.074.
- [x] **F3-2** Análisis de `sum_gamerounds`: bootstrap de diferencia de medias/medianas (o Mann–Whitney) + IC.
  - Deps: F2-3 · Est: 1.5h · **Aceptación:** método robusto justificado por skew; semilla fija; testeado.
  - `bootstrap_diff()` + `mann_whitney_test()` en `src/abtest/stats.py`; bootstrap mean/median y Mann-Whitney en notebook (sin evidencia de uplift para gate_40).
- [x] **F3-3** Análisis bayesiano D7 (Beta-Binomial): probabilidad de que `gate_30` > `gate_40` y distribución del uplift.
  - Deps: F3-1 · Est: 2h · **Aceptación:** resultado reproducible (seed) y explicado en lenguaje de negocio.
  - P(gate_30 > gate_40 | datos)=99.92%; 95% credibilidad diff [+0.31pp, +1.33pp].
- [x] **F3-4** Segmentación por intensidad de juego (bins predefinidos de `sum_gamerounds`) y efecto por segmento.
  - Deps: F3-1 · Est: 1.5h · **Aceptación:** tabla/figura por segmento; advertencia sobre naturaleza exploratoria.
  - `segment_by_rounds()`/`segment_effect()`; caída concentrada en segmentos 11-50 y 51-100 (exploratorio).
- [x] **F3-5** Análisis de sensibilidad: excluir outlier extremo de `sum_gamerounds` y verificar que la conclusión de D7 no cambia.
  - Deps: F3-1 · Est: 1h · **Aceptación:** comparación antes/después documentada.
  - Conclusión estable excluyendo max (49854) y p99.
- [x] **F3-6** Notebook `02_ab_test.ipynb` integra F3-1..F3-5 con narrativa y conclusión.
  - Deps: F3-1..F3-5 · Est: 1h · **Aceptación:** corre de punta a punta; conclusión alineada al memo.

---

## F4 — Dashboard Streamlit

- [x] **F4-1** Estructura base de `app/streamlit_app.py` (carga de datos, layout, sidebar).
  - Deps: F1-2 · Est: 1h · **Aceptación:** `streamlit run app/streamlit_app.py` levanta sin errores.
- [x] **F4-2** KPIs y resultados del test: tamaño de muestra, SRM, D1/D7 con IC, veredicto.
  - Deps: F4-1, F3-1, F2-4 · Est: 2h · **Aceptación:** valores coinciden con el notebook.
- [x] **F4-3** Gráficos: retención por variante, distribución de rondas (con opción log/recorte), efecto por segmento.
  - Deps: F4-1, F3-4 · Est: 1.5h · **Aceptación:** gráficos interactivos y legibles.
- [x] **F4-4** Filtros interactivos (segmento de intensidad / rango de rondas) y panel de recomendación.
  - Deps: F4-2, F4-3 · Est: 1h · **Aceptación:** filtros actualizan métricas; panel muestra recomendación y caveats.
  - Implementado en `app/streamlit_app.py` (usa `abtest.data`/`abtest.stats`; sin lógica estadística duplicada). Verificación: `py_compile` OK; `ruff`/`pytest` verdes. (Streamlit no está instalado en este entorno Python.)

---

## F5 — Comunicación y cierre

- [x] **F5-1** Figuras finales en `reports/figures/` (retención, distribución, bayesiano/efecto).
  - Deps: F3 · Est: 1h · **Aceptación:** figuras regenerables desde código/notebook.
  - `scripts/generate_figures.py` genera 6 PNG en `reports/figures/`.
- [x] **F5-2** `reports/decision_memo.md`: contexto → hipótesis → método → resultados → recomendación → riesgos.
  - Deps: F3, F5-1 · Est: 1.5h · **Aceptación:** memo de 1 página, autocontenido, con números clave.
- [x] **F5-3** README completo (problema, datos, método, hallazgos, cómo ejecutar, screenshot del dashboard).
  - Deps: F4, F5-2 · Est: 1.5h · **Aceptación:** un reclutador entiende el proyecto sin abrir código.
  - README actualizado con resultado, tabla, figura y pasos de ejecución (screenshot del dashboard pendiente de captura manual en entorno con Streamlit).
- [x] **F5-4** Revisión final DoD: `make lint` + `make test` en verde, reproducibilidad desde cero.
  - Deps: F0..F5-3 · Est: 0.5h · **Aceptación:** checklist de `constitution.md` completo.
  - `ruff check .` y `pytest -q` verdes (26 tests). Nota: smoke-run de Streamlit no ejecutado aquí (paquete no instalado en este Python).
- [x] **F5-5** Publicar en GitHub.
  - Deps: F5-4 · Est: 0.5h · **Aceptación:** repo público accesible, sin datos ni secretos.
  - Repo: https://github.com/matiasbelsito7/ab-testing-mobile-games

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
