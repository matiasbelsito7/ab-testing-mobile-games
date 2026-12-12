# Diseño experimental — Cookie Cats A/B Test

> Documento de diseño (preregistro interno). Se define **antes** de interpretar el resultado de la métrica primaria.

## 1. Contexto

Cookie Cats muestra una puerta (*gate*) que obliga a esperar o pagar para seguir. La puerta actual está en el **nivel 30**. El experimento mueve la puerta al **nivel 40** para un grupo de usuarios nuevos.

- **Unidad de randomización:** `userid` (jugador).
- **Control (A):** `gate_30` (n = 44.700).
- **Tratamiento (B):** `gate_40` (n = 45.489).
- **Ventana de observación:** primeros 14 días post-instalación (según dataset).

## 2. Hipótesis

Sea `p30` y `p40` la tasa de retención D7 de control y tratamiento.

- **H0:** `p30 - p40 = 0` (mover el gate a 40 no cambia la retención D7).
- **H1 (two-sided):** `p30 - p40 != 0`.

Se usa prueba bilateral porque el cambio podría ayudar o dañar la retención.

## 3. Métricas

| Métrica | Rol | Definición | Dirección deseada |
|---------|-----|------------|-------------------|
| `retention_7` | **Primaria** | Usuario vuelve a jugar el día 7 | Mayor es mejor |
| `retention_1` | Secundaria | Usuario vuelve a jugar el día 1 | Mayor es mejor |
| `sum_gamerounds` | Guardrail / secundaria | Rondas jugadas en 14 días | No degradar de forma relevante |

**Regla:** la decisión se basa en la métrica primaria. Las secundarias/guardrails informan riesgos y trade-offs, no “salvan” un resultado primario nulo.

## 4. Parámetros estadísticos

- **Significancia (α):** 0.05 (two-sided).
- **Potencia objetivo:** 0.80.
- **Baseline (observado, gate_30):** D7 = 19.02% (referencia de magnitud, no usado para elegir hipótesis).
- **MDE (post-hoc, dado n ≈ 45.000/grupo, baseline 19.02%):** ~**0.73 pp absoluto** (~3.84% relativo).

Interpretación del MDE: con este tamaño muestral, el test puede detectar caídas/mejoras de ~0.7 puntos porcentuales en D7 con 80% de potencia. Diferencias menores pueden ser reales pero no detectables con alta potencia.

## 5. Chequeos de validez (antes de leer resultado)

1. **SRM:** chi-cuadrado contra asignación 50/50. Alerta si p < 0.01.
2. **Calidad de datos:** sin duplicados de `userid`, sin nulos, dominios válidos (ver `reports/data_quality_summary.md`).
3. **Balance:** tamaños de grupo cercanos (44.700 vs 45.489).

## 6. Método de análisis

- **D1/D7 (proporciones):** z-test de dos proporciones, diferencia absoluta (gate_30 - gate_40), IC 95%, lift relativo.
- **`sum_gamerounds` (cola larga):** bootstrap de diferencia de medias/medianas + test no paramétrico (Mann–Whitney) como robustez. No usar solo media sin revisar outliers.
- **Bayesiano (complementario):** Beta-Binomial para D7; reportar P(gate_30 > gate_40 | datos) y distribución del uplift.
- **Segmentación (exploratoria):** efecto por intensidad de juego (bins predefinidos de `sum_gamerounds`). Etiquetar como exploratoria; no ajustar la decisión primaria por hallazgos post-hoc sin corrección.
- **Sensibilidad:** repetir D7 excluyendo el outlier extremo de `sum_gamerounds` (máx. observado 49.854) para confirmar que no domina la conclusión.

## 7. Regla de decisión

- **No-ship (recomendado por defecto si D7 cae):** si D7 de `gate_40` es menor que `gate_30` con evidencia estadística y tamaño de efecto prácticamente relevante (≥ ~0.5–1.0 pp o equivalente al MDE de negocio).
- **Ship:** si D7 de `gate_40` es mayor o igual con evidencia suficiente y sin degradación material en guardrails.
- **Iterar / más datos:** si el efecto es pequeño, incierto, o hay señales contradictorias entre segmentos/guardrails.

## 8. Riesgos y limitaciones

- No hay fechas: no se puede evaluar novelty effect temporal.
- Dataset solo cubre 14 días y D1/D7; no mide retención de largo plazo ni monetización.
- `sum_gamerounds` es fuertemente asimétrico; la media es sensible a outliers.
- Significancia estadística con n grande no implica impacto de negocio; priorizar tamaño de efecto + IC.
