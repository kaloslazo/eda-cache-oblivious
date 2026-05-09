# Cache-Oblivious Static Search Tree
## Comparación experimental con BST de punteros

**Integrantes:** Kalos Lazo y Lenin Chavez
**Curso:** Estructuras de Datos y Algoritmos  
**Hardware:** Apple M5 — L1: 64KB, L2: 6MB, RAM: 16GB, cache line: 128 bytes

---

## 1. Descripción

Se implementaron dos estructuras de búsqueda estática sobre enteros de 32 bits:

- **BST con punteros:** árbol binario de búsqueda balanceado, inserción aleatoria
- **Static Tree (vEB layout):** árbol binario completo almacenado en memoria usando el layout van Emde Boas, que divide recursivamente la altura a la mitad para maximizar la localidad de cache

Ambas estructuras se construyeron con los mismos N elementos y se consultaron con las mismas Q queries aleatorias.

**Parámetros:**

| Parámetro | Valor |
|-----------|-------|
| N (mínimo) | 1,000,000 |
| Q (queries) | 1,000,000 |
| T (repeticiones) | 10 |
| B (enteros por cache line) | 32 |

---

## 2. Hardware

| Componente | Valor |
|---|---|
| Procesador | Apple M5 |
| L1 data cache | 64 KB |
| L2 cache | 6 MB |
| RAM | 16 GB (memoria unificada) |
| Cache line | 128 bytes |
| B = enteros por cache line | 32 |

El valor de B determina la complejidad teórica de cache misses del vEB:
`O(log_B N) = O(log_32 N) = O(h/5)` vs `O(log N) = O(h)` del BST.

---

## 3. Resultados

![tabla](graficos/07_tabla.png)

Todos los experimentos pasaron la verificación de correctitud (hits BST == hits vEB).

---

## 4. Análisis

### 4.1 Tiempo por query

![tiempo](graficos/01_tiempo_bst_vs_veb.png)

El BST crece mucho más rápido que el vEB a medida que N aumenta.
La línea punteada marca el punto de cruce (~N=2M), donde el vEB empieza a ganar.

### 4.2 Speedup

![speedup](graficos/02_speedup.png)

Para N ≤ 1M el BST gana porque ambas estructuras caben en L2 (6MB) y el vEB tiene
overhead de acceder tres arrays distintos por nodo visitado (`veb_array`, `left_child`, `right_child`).
A partir de N=2M el BST supera el tamaño del cache y el vEB toma ventaja definitiva.

### 4.3 Crecimiento relativo

![relativo](graficos/05_crecimiento_relativo.png)

Normalizando ambas curvas a N=500K: el BST crece 22x de N=500K a N=10M,
mientras el vEB solo crece 5.4x. Esto confirma que el layout vEB amortigua
el costo de memoria al crecer N.

### 4.4 Speedup vs complejidad teórica

![teoria](graficos/06_speedup_vs_teoria.png)

El eje X es `log_32(N) = h/5`, que representa los cache misses teóricos del vEB.
El speedup crece consistentemente con este valor, validando que el comportamiento
observado sigue la predicción teórica del modelo cache-oblivious.

### 4.5 Vista general

![dashboard](graficos/08_dashboard.png)

---

## 5. Conclusiones

- El punto de cruce está entre N=1M y N=2M, coincidiendo con el tamaño del L2 (6MB).
  Cuando el árbol cabe en cache, el BST no sufre cache misses y su menor overhead lo hace más rápido.

- Para N=10M el speedup es **2.43x**, con tendencia creciente hacia el valor teórico
  de `log_2(N) / log_32(N) = 24 / 4.8 = 5x`.

- La brecha entre speedup observado (2.43x) y teórico (5x) se explica por la arquitectura
  de memoria unificada del Apple M5, que penaliza menos los accesos dispersos en RAM
  que una arquitectura x86 tradicional.

- El vEB es consistente: de N=2M a N=10M su tiempo crece solo 3x,
  mientras el BST crece 4.3x en el mismo rango.