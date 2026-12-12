# Decision Memo — Cookie Cats Gate A/B Test

**Fecha:** 2026-12-11  
**Decisión recomendada:** **NO-SHIP** (mantener `gate_30`)  
**Owner:** Data Analyst

## 1. Contexto y pregunta

Cookie Cats (Tactile) obliga a esperar/pagar en una “puerta” (*gate*). El experimento evaluó mover la primera puerta del **nivel 30** (control) al **nivel 40** (tratamiento) para usuarios nuevos.

**Pregunta:** ¿Mover el gate a nivel 40 mejora o daña la retención D7?

## 2. Diseño (preregistrado)

- **Población:** 90.189 usuarios (gate_30=44.700, gate_40=45.489).
- **Métrica primaria:** `retention_7` (D7).
- **Secundarias/guardrails:** `retention_1`, `sum_gamerounds`.
- **Test:** z-test de dos proporciones (two-sided), α=0.05, potencia objetivo 80%.
- **MDE post-hoc:** ~0.73 pp absoluto (≈3.84% relativo) con baseline D7 19.02%.
- **Chequeo de validez:** SRM chi-cuadrado (alerta p<0.01). Resultado: chi²=6.90, **p=0.00861 (ALERTA)**; desbalance absoluto pequeño (~0.44 pp) pero detectable por n grande.

Detalle completo: `reports/experiment_design.md`.

## 3. Resultados

### Métrica primaria (D7)

| Variante | D7 | N |
|---|---:|---:|
| gate_30 (control) | 19.02% | 44,700 |
| gate_40 (tratamiento) | 18.20% | 45,489 |

- **Diferencia (gate_30 - gate_40): +0.820 pp** (IC 95% **[+0.312, +1.328] pp**)
- **Lift relativo:** +4.51% a favor de gate_30
- **p-value:** 0.00155 (significativo)
- **Bayesiano (Beta-Binomial, prior uniforme):** P(gate_30 > gate_40 | datos) = **99.92%**; 95% credibilidad diff [+0.309, +1.328] pp.

**Lectura:** gate_40 **reduce** la retención D7. El efecto es pequeño en pp pero estadísticamente robusto y contrario al objetivo.

### Secundarias / guardrails

- **D1:** 44.82% (gate_30) vs 44.23% (gate_40), diff +0.591 pp, IC95% [-0.058, +1.239], p=0.074 (no concluyente, misma dirección).
- **sum_gamerounds (skew alto, outlier 49,854):** sin evidencia robusta de uplift para gate_40.
  - Mann-Whitney p=0.0502 (mediana 17 vs 16).
  - Bootstrap mean diff +1.16 (IC95% [-0.96, +4.08], p_boot=0.38) — sensible a outlier.
  - Bootstrap median diff +1.0 (IC95% [0.0, +1.0], p_boot=0.14).

### Segmentación (exploratoria) y sensibilidad

- **Segmentos:** la caída D7 de gate_40 se concentra en usuarios de **11-50** (+1.21 pp a favor de gate_30, p=0.00075) y **51-100** (+4.78 pp, p<0.0001). Otros segmentos no muestran diferencia clara.
- **Sensibilidad:** conclusión estable al excluir el outlier máximo y al recortar p99 (diff ~+0.82/+0.83 pp, p<0.002).

## 4. Recomendación

**No mover el gate al nivel 40. Mantener `gate_30`.**

Razonamiento:
1. La métrica primaria (D7) empeora con gate_40 con significancia estadística y soporte bayesiano muy alto.
2. No hay compensación en D1 ni en engagement (rondas) que justifique el trade-off.
3. El daño aparece en segmentos de usuarios comprometidos (11–100 rondas), valiosos para retención.

## 5. Riesgos y limitaciones

- **SRM alertado (p=0.0086):** aunque el desbalance es pequeño, se recomienda revisar la aleatorización/logging antes de futuros tests.
- **Horizonte corto:** solo D1/D7 y 14 días de juego; no mide monetización, churn de largo plazo ni LTV.
- **Outlier extremo** en rondas (49,854) tratado con métodos robustos/sensibilidad, no eliminado.
- **Sin dimensión temporal:** no se puede evaluar novelty effect.
- **Segmentación exploratoria:** útil para hipótesis, no para decisión primaria.

## 6. Próximos pasos

1. Validar instrumentación de asignación (SRM) y repetir experimento si hay duda de integridad.
2. Si producto insiste en probar gate_40, definir experimento con guardrails de monetización y retención a 14/30 días.
3. Explorar variantes intermedias (p. ej. gate_35) o cambios de mecánica distintos al desplazamiento de gate.

## Evidencia

- Notebooks: `notebooks/01_eda.ipynb`, `notebooks/02_ab_test.ipynb`
- Figuras: `reports/figures/`
- Código/tests: `src/abtest/`, `tests/` (`pytest -q` verde)
- Dashboard: `app/streamlit_app.py`
