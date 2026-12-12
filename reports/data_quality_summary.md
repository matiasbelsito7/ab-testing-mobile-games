# Resumen de calidad de datos

Fuente: `data/raw/cookie_cats.csv` (Kaggle / mirror público GitHub de ryanschaub).

| Check | Resultado |
|------|-----------|
| Filas | 90.189 |
| Duplicados `userid` | 0 |
| Nulos (todas las columnas) | 0 |
| Versiones | `gate_30`: 44.700 · `gate_40`: 45.489 |
| Rango `sum_gamerounds` | 0 a 49.854 |
| `retention_1` rate | 44.521% |
| `retention_7` rate | 18.606% |
| SHA256 | `5AB54D761FBDDCD50DE7B88E4EAF7837CBA4569474F50C043A4D17EE342C46BD` |
| Tamaño | 2.707.297 bytes |

Notas:
- El dataset carga y pasa las validaciones de esquema/dominio definidas en `src/abtest/data.py`.
- Se observa un outlier extremo en `sum_gamerounds` (49.854). No se elimina; se trata en análisis de sensibilidad (F3-5).
- La diferencia de tamaño entre grupos (44.700 vs 45.489) se evalúa formalmente con el chequeo SRM (F2-4).
