# Connect 4 vs AI 🔴🟡

Juego de Conecta 4 (Human vs AI) con interfaz gráfica en **Pygame**, donde la IA utiliza el algoritmo **Minimax con poda Alpha-Beta** para elegir sus movimientos, con tres niveles de dificultad.

## ¿Qué hace?

Un jugador humano se enfrenta a una IA en el clásico Conecta 4:

- Tablero interactivo de 7 columnas x 6 filas con animación de caída de fichas
- Menú de selección de dificultad (`EASY`, `MEDIUM`, `HARD`), que ajusta la profundidad de búsqueda del algoritmo alpha-beta
- Detección de victoria (horizontal, vertical y ambas diagonales), empate, y resaltado visual de las fichas ganadoras
- Reinicio rápido (`R`) o vuelta al menú (`M`) al terminar una partida

## Arquitectura de la IA

El módulo `connect4_ia.py` implementa una estructura genérica de árbol de búsqueda (`Node`, `Tree`) reutilizable para distintos algoritmos de búsqueda:

- Búsqueda en anchura (BFS) y profundidad (DFS)
- Costo uniforme
- Best-First
- A*
- **Minimax**
- **Alpha-Beta pruning** (el que efectivamente usa el juego)

`NodeConnect4` especializa esa estructura genérica para el dominio de Conecta 4: genera los estados hijos según la columna jugada, evalúa líneas de 4 fichas (horizontales, verticales, diagonales) y define una función heurística que pondera:

- Líneas con 1, 2 o 3 fichas propias sin bloqueo del oponente
- Control de la columna central (mayor peso estratégico)
- Detección de victoria/derrota inminente

La dificultad seleccionada en el menú controla la profundidad (`depth`) del alpha-beta: `EASY` = 1, `MEDIUM` = 2, `HARD` = 5.

## Archivos

| Archivo | Contenido |
|---|---|
| `connect4_game.py` | Interfaz gráfica (Pygame): menú, tablero, animaciones, estado del juego |
| `connect4_ia.py` | Estructura de árbol de búsqueda genérica + implementación específica de Conecta 4 + algoritmo alpha-beta |

## Instalación

```bash
git clone https://github.com/samumedigo1411/Connect_4_NAO_Robot.git
cd Connect_4_NAO_Robot
pip install pygame numpy pydot ipython
```

## Cómo jugar

```bash
python connect4_game.py
```

1. Elige la dificultad en el menú (`EASY`, `MEDIUM`, `HARD`).
2. Haz clic en la columna donde quieres soltar tu ficha (rojas para el jugador).
3. Espera el turno de la IA (fichas amarillas).
4. Al terminar la partida: `R` reinicia con la misma dificultad, `M` vuelve al menú.

## Notas técnicas

- `connect4_ia.py` importa `pydot` e `IPython.display` para la función `draw()` del árbol (visualización con Graphviz), aunque el juego no la usa en tiempo de ejecución — es útil solo si quieres depurar o visualizar el árbol de búsqueda por separado.
- No requiere conexión a internet, credenciales, ni hardware externo — corre completamente local.

## Estado del proyecto

Proyecto de práctica de algoritmos de búsqueda e IA aplicada a juegos 🚧
