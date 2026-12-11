# Constitución del Proyecto — Principios de Ingeniería

> Este documento define las **reglas no negociables** del repositorio. Todo
> cambio (humano o agente IA) debe cumplirlas. En caso de conflicto, prevalece
> este documento sobre cualquier otra guía.

---

## Artículo 1 — Calidad de código

1. **Python** se formatea y lintea con **ruff** (formatter + linter). Sin excepciones.
2. Todo código nuevo debe pasar `ruff check` y `ruff format --check` sin errores.
3. Las funciones de análisis deben ser **puras y testeables** (sin efectos
   secundarios ocultos ni estado global). La lógica estadística vive en `src/abtest/`, no en notebooks ni en la UI.
4. Se exige **type hints** en funciones públicas de `src/`.
5. Sin `print` para logging: usar el módulo `logging`.
6. Sin secretos hardcodeados. Credenciales solo vía variables de entorno (`.env`).
7. No duplicar lógica: la app Streamlit y los notebooks importan desde `src/abtest/`.

## Artículo 2 — Convenciones de nombres

- **Columnas / variables:** `snake_case`, sin acentos ni espacios.
- **Notebooks:** numerados por orden de ejecución (`01_eda.ipynb`, `02_ab_test.ipynb`).
- **Funciones:** verbos descriptivos (`compute_retention_rate`, `check_srm`).
- **Figuras:** nombre descriptivo en `reports/figures/` (p. ej. `d7_retention_by_variant.png`).
- **Ramas git:** `feature/<slug>`, `fix/<slug>`, `docs/<slug>`.
- **Módulos:** un propósito claro por archivo dentro de `src/abtest/`.

## Artículo 3 — Calidad de datos (obligatoria)

Antes de analizar, el dataset debe superar estas validaciones (en código, no manuales):

1. **Esquema:** columnas esperadas presentes con tipos compatibles.
2. **Unicidad:** `userid` sin duplicados.
3. **No nulos:** `userid`, `version`, `sum_gamerounds`, `retention_1`, `retention_7` sin nulos.
4. **Dominio válido:** `version` ∈ {`gate_30`, `gate_40`}; `retention_1`, `retention_7` ∈ {0, 1} (o booleanos).
5. **Rangos:** `sum_gamerounds` >= 0 (entero).

Implementación: validaciones explícitas en `src/abtest/` (pandera o checks equivalentes) ejecutadas en tests y al cargar datos.

## Artículo 4 — Rigor estadístico (obligatorio)

1. **Preregistro interno:** la hipótesis, la métrica primaria y el criterio de decisión se documentan en `specs.md`/`reports/` **antes** de interpretar resultados.
2. **Métrica primaria única:** `retention_7` (D7). Las demás son secundarias/guardrails.
3. **Reporte completo:** siempre reportar tamaño de efecto (diferencia absoluta y relativa), intervalo de confianza y p-valor; nunca solo el p-valor.
4. **No HARKing / p-hacking:** no cambiar la métrica primaria ni la regla de parada después de ver los datos. Cualquier análisis exploratorio se etiqueta como tal.
5. **Supuestos y chequeos:** verificar SRM (chi-cuadrado) y balance de grupos antes de concluir. Usar el test adecuado a la distribución (proporciones para retención; método robusto/bootstrap o no paramétrico para `sum_gamerounds` por su cola larga).
6. **Múltiples comparaciones:** si se evalúan varias métricas/segmentos, declarar cuáles son confirmatorias y ajustar o interpretar con cautela.
7. **Significancia práctica:** una diferencia estadísticamente significativa debe evaluarse por impacto de negocio (MDE / uplift mínimo relevante).

## Artículo 5 — Testing

1. Cada función crítica de `src/abtest/` tiene al menos un test con **pytest**.
2. Los tests deben ser **deterministas** (semillas fijas, sin dependencia de red ni de fecha actual).
3. Los tests no dependen del CSV real grande; usan fixtures pequeñas sintéticas.
4. Cobertura mínima objetivo en `src/abtest/`: **70%**.

## Artículo 6 — Documentación

1. Cada notebook incluye un bloque de conclusión con hallazgo y limitación.
2. `reports/decision_memo.md` es obligatorio: contexto → método → resultado → recomendación (ship / no-ship / iterar).
3. Toda figura usada en el memo/README debe poder regenerarse desde código.
4. Cambios de criterio estadístico se documentan (qué y por qué).

## Artículo 7 — Reproducibilidad

1. El entorno se instala con `make setup` (o `pip install -r requirements.txt`).
2. Las dependencias se fijan en `requirements.txt` / `pyproject.toml`.
3. Análisis aleatorio (bootstrap, simulaciones) usa **semilla fija** declarada.
4. Sin pasos manuales no documentados; todo corre desde scripts, notebooks o `make`.

## Artículo 8 — Seguridad y ética de datos

1. `.env` nunca se versiona; se documenta en `.env.example` si aplica.
2. Datos crudos en `data/` **no** se suben al repo (`.gitignore`).
3. El dataset es público y anonimizado; aun así, no registrar PII en logs ni outputs.
4. No fabricar ni alterar datos fuente; los outliers se documentan, no se borran en silencio.

---

## Definition of Done (por tarea)

Una tarea se considera terminada solo si:

- [ ] El código cumple Artículos 1–2 (lint + naming).
- [ ] Existen tests relevantes y pasan (Artículo 5).
- [ ] Las validaciones de datos pasan (Artículo 3).
- [ ] El criterio estadístico se respeta cuando aplica (Artículo 4).
- [ ] La documentación/notebook/memo está actualizada (Artículo 6).
- [ ] `make lint` y `make test` en verde.
- [ ] El resultado es reproducible desde cero (Artículo 7).
- [ ] No se commitean secretos ni datos (Artículo 8).
