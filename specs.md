# Especificación del Proyecto — A/B Testing: Mobile Games (Cookie Cats)

> **Estado:** Borrador v1.0  
> **Owner:** Data Analyst  
> **Última actualización:** 2026-12-11

---

## 1. Problema y contexto

**Cookie Cats** es un juego móvil *free-to-play* de tipo *match-3* (Tactile Entertainment). A medida que el jugador avanza, encuentra "puertas" (*gates*) que obligan a esperar o pagar para continuar, modulando el ritmo de juego.

Actualmente la primera puerta está en el **nivel 30**. El equipo de producto considera moverla al **nivel 40** y necesita evidencia causal antes de desplegar el cambio a toda la base.

Se realizó un experimento controlado (A/B test): un grupo de jugadores nuevos vio la puerta en el nivel 30 (control) y otro en el nivel 40 (tratamiento). El dataset público contiene ~90.000 jugadores asignados al experimento.

**Pregunta de negocio:** ¿Mover la puerta del nivel 30 al 40 mejora (o daña) la retención y el engagement de los jugadores?

---

## 2. Objetivos

1. Validar la **integridad del experimento** (balance de grupos, SRM, calidad de datos).
2. Estimar el **impacto causal** del cambio sobre la retención D7 (métrica primaria).
3. Evaluar métricas secundarias/guardrails (D1, rondas jugadas) para detectar trade-offs.
4. Cuantificar la incertidumbre (intervalos de confianza) y la **relevancia práctica**.
5. Entregar una **recomendación de negocio** (ship / no-ship / iterar) apoyada en evidencia.
6. Publicar un **dashboard interactivo** (Streamlit) para explorar resultados.

### No-objetivos (fuera de alcance)

- Análisis causal observacional fuera del experimento (no hay datos pre/post reales más allá del test).
- Modelos predictivos de churn o LTV.
- Implementación en producción del cambio en el juego.
- Inferencia sobre efectos de largo plazo (> D7) porque el dataset no los incluye.

---

## 3. Stakeholders / personas

| Persona | Necesidad principal | Consumo |
|---------|---------------------|---------|
| Product Manager | Decidir si mover el gate a nivel 40 | Decision memo + dashboard |
| Game Design | Entender impacto en engagement/ritmo de juego | EDA + segmentación |
| Data / Analítica | Reproducibilidad y rigor del análisis | Repo, notebooks, tests |
| Ingeniería | Confianza en que el experimento fue válido | Chequeos SRM/calidad |

---

## 4. Fuente de datos

Dataset: **Mobile Games A/B Testing – Cookie Cats** (Kaggle, autor: yufengsui / Tactile). Archivo único: `cookie_cats.csv`.

| Columna | Tipo | Descripción |
|---------|------|-------------|
| `userid` | int | Identificador único del jugador (unidad de randomización) |
| `version` | string | Variante: `gate_30` (control) / `gate_40` (tratamiento) |
| `sum_gamerounds` | int | Nº de rondas jugadas durante los primeros 14 días tras instalar |
| `retention_1` | bool | ¿Volvió a jugar 1 día después de instalar? |
| `retention_7` | bool | ¿Volvió a jugar 7 días después de instalar? |

**Tamaño esperado:** 90.189 filas (≈ 44.700 por grupo).

**Notas de calidad conocidas:**
- `sum_gamerounds` tiene distribución altamente sesgada a la derecha (cola larga) y un outlier extremo (~50.000 rondas).
- Posibles duplicados de `userid` (a validar).
- No hay marcas de tiempo; se asume que la asignación fue aleatoria y contemporánea.

---

## 5. Requisitos funcionales

### RF-1 Ingesta y validación
- Cargar `cookie_cats.csv` desde `data/raw/`.
- Validar esquema, unicidad de `userid`, nulos, dominios y rangos (ver Art. 3 de la constitución).
- Registrar conteos por variante y resumen de calidad.

### RF-2 Análisis exploratorio (EDA)
- Distribución de `sum_gamerounds` (global y por variante), incluyendo tratamiento de la cola larga.
- Tasas de retención D1/D7 por variante.
- Balance de tamaños de grupo y chequeo visual.

### RF-3 Diseño experimental (documentado)
- Hipótesis nula/alternativa para la métrica primaria.
- Definición de métrica primaria, secundarias y guardrails.
- Cálculo de MDE / potencia (a priori o post-hoc documentado) con α=0.05, potencia objetivo 0.8.
- Regla de decisión predefinida.

### RF-4 Análisis estadístico
- **SRM:** test chi-cuadrado de proporción 50/50.
- **Retención (D1/D7):** z-test de diferencia de proporciones (two-sided) + IC 95% + tamaño de efecto (diferencia absoluta y lift relativo).
- **Rondas jugadas:** comparación robusta (bootstrap de diferencia de medias/medianas o Mann–Whitney) por la no normalidad.
- **Bayesiano (complementario):** modelo Beta-Binomial para D7; probabilidad de que `gate_30` > `gate_40` y distribución del uplift.
- **Segmentación:** efecto por intensidad de juego (p. ej. cuantiles de `sum_gamerounds` pre-definidos o bins interpretables).
- **Sensibilidad:** repetir análisis principal excluyendo outlier extremo y reportar si la conclusión cambia.

### RF-5 Reporte y recomendación
- Notebook(s) reproducibles con conclusiones por sección.
- `reports/decision_memo.md` (1 página): contexto, hipótesis, método, resultados, recomendación (ship / no-ship / iterar), riesgos/limitaciones.
- Figuras clave en `reports/figures/`.

### RF-6 Dashboard (Streamlit)
- App en `app/streamlit_app.py` ejecutable con `streamlit run app/streamlit_app.py`.
- Muestra: tamaño de muestra por variante, SRM, tasas D1/D7 con IC, distribución de rondas, resultado del test y recomendación.
- Filtros interactivos mínimos: segmento por intensidad de juego (o rango de rondas) y selección de métrica.
- La lógica de cálculo se importa desde `src/abtest/` (sin duplicar fórmulas en la UI).

---

## 6. Requisitos no funcionales

- **Reproducibilidad:** `make setup && make test` y los notebooks corren desde cero.
- **Determinismo:** semillas fijas en bootstrap/simulaciones.
- **Calidad:** ruff en verde; tests pytest en verde.
- **Trazabilidad:** cada cifra del memo es rastreable a una función/notebook.
- **Rendimiento:** el análisis corre en < 2 min en una laptop normal; la app carga en segundos.

---

## 7. Métricas y KPIs del experimento

| Métrica | Tipo | Definición | Criterio |
|---------|------|------------|----------|
| `retention_7` | **Primaria** | % de usuarios que vuelven el día 7 | Diferencia absoluta y relativa gate_40 vs gate_30; decisión principal |
| `retention_1` | Secundaria | % de usuarios que vuelven el día 1 | Soporte direccional |
| `sum_gamerounds` | Guardrail / secundaria | Rondas jugadas en 14 días | No degradar engagement de forma relevante |
| SRM | Chequeo de validez | Proporción observada vs 50/50 | p-value chi² > 0.01 (alerta si falla) |

**Parámetros estadísticos por defecto:** α = 0.05, potencia = 0.80, test two-sided. El MDE se calcula y documenta en F2.

---

## 8. Criterios de éxito del proyecto

- [ ] Validaciones de datos (Art. 3) pasan sobre el dataset.
- [ ] SRM verificado y documentado.
- [ ] Resultado de D7 reportado con efecto + IC 95% + p-valor + conclusión práctica.
- [ ] Análisis bayesiano y de sensibilidad incluidos.
- [ ] `make lint` y `make test` en verde.
- [ ] `reports/decision_memo.md` con recomendación clara y justificada.
- [ ] `streamlit run app/streamlit_app.py` levanta y muestra resultados consistentes.
- [ ] README permite entender el proyecto sin abrir el código.

---

## 9. Entregables

1. Repositorio versionado con código, notebooks y tests.
2. `reports/decision_memo.md` (recomendación de negocio).
3. Dashboard Streamlit (`app/streamlit_app.py`).
4. Figuras en `reports/figures/`.
5. Documentos: `specs.md`, `constitution.md`, `AGENTS.md`, `tasks.md`, `README.md`.

---

## 10. Supuestos y riesgos

| Tipo | Descripción | Mitigación |
|------|-------------|------------|
| Supuesto | La asignación fue aleatoria e independiente por `userid` | Chequeo SRM + balance de tamaños |
| Supuesto | No hay contaminación entre grupos (mismo usuario en ambos) | Validar unicidad de `userid` |
| Riesgo | Efecto real menor al MDE detectable | Reportar potencia/MDE post-hoc; no concluir "no hay efecto" sin contexto |
| Riesgo | Outlier extremo en `sum_gamerounds` distorsiona medias | Usar mediana/bootstrap y análisis de sensibilidad |
| Riesgo | Paradoja de significancia práctica (n grande) | Reportar tamaño de efecto y umbral de negocio |
| Riesgo | Dataset sin fechas impide detectar novelty/temporalidad | Declarar como limitación en el memo |
