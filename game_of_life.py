# Game of Life - Secuencial con modo Benchmark
# Muestra estado inicial y final solo si la matriz es pequeña (≤50x50)

import time
import random
import sys
from typing import List, Tuple

Grid = List[List[int]]

def create_grid(rows: int, cols: int, fill=0) -> Grid:
    return [[fill for _ in range(cols)] for _ in range(rows)]

def random_grid(rows: int, cols: int, prob_alive=0.25, seed=None) -> Grid:
    if seed is not None:
        random.seed(seed)
    return [[1 if random.random() < prob_alive else 0 for _ in range(cols)] for _ in range(rows)]

def count_neighbors(grid: Grid, r: int, c: int) -> int:
    rows, cols = len(grid), len(grid[0])
    count = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                count += grid[nr][nc]
    return count

def step(grid: Grid) -> Grid:
    rows, cols = len(grid), len(grid[0])
    new = create_grid(rows, cols, 0)
    for r in range(rows):
        for c in range(cols):
            n = count_neighbors(grid, r, c)
            if grid[r][c] == 1:
                if n < 2:
                    new[r][c] = 0  # soledad
                elif n in (2, 3):
                    new[r][c] = 1  # sobrevive
                else:
                    new[r][c] = 0  # sobrepoblación
            else:
                if n == 3:
                    new[r][c] = 1  # nace
                else:
                    new[r][c] = 0
    return new

def grid_to_str(grid: Grid, alive_char='O', dead_char='.') -> str:
    return "\n".join("".join(alive_char if cell else dead_char for cell in row) for row in grid)

def run_simulation(grid: Grid, generations: int = 50, pause: float = 1.0,
                   benchmark: bool = False) -> Tuple[Grid, float]:
    """
    Ejecuta la simulación.
    Si benchmark == True: no imprime por generación ni pausa.
    Retorna (grid_final, elapsed_time_seconds).
    """
    current = grid
    elapsed = 0.0

    if benchmark:
        t0 = time.time()
        for _ in range(generations):
            current = step(current)
        t1 = time.time()
        elapsed = t1 - t0
        return current, elapsed
    else:
        print("\nSimulación iniciada - generaciones:", generations)
        for gen in range(1, generations + 1):
            print(f"\nGeneración {gen}:")
            print(grid_to_str(current))
            current = step(current)
            time.sleep(pause)
        print("\nSimulación finalizada.")
        return current, 0.0

def simple_interface_demo():
    print("=== Juego de la Vida (secuencial) ===\n")
    try:
        rows = int(input("Filas (ej. 20): ") or "20")
        cols = int(input("Columnas (ej. 40): ") or "40")
    except Exception:
        print("Entrada no válida. Usando 20x40 por defecto.")
        rows, cols = 20, 40

    gens = int(input("Número de generaciones a simular (ej. 50): ") or "50")
    bm_choice = input("¿Hacer benchmark (sin imprimir cada gen)? s/n (default n): ") or "n"
    benchmark = bm_choice.strip().lower().startswith("s")

    print("\nInicializando tablero aleatorio con 25% de celdas vivas...")
    grid = random_grid(rows, cols, prob_alive=0.25)

    # Mostrar estado inicial solo si la matriz es pequeña
    if rows <= 50 and cols <= 50:
        print("\nEstado inicial:")
        print(grid_to_str(grid))

    if benchmark:
        final, elapsed = run_simulation(grid, generations=gens, pause=0.0, benchmark=True)
        print(f"\nBenchmark finalizado: tiempo total de cómputo = {elapsed:.6f} segundos")
        print(f"Tiempo promedio por generación = {elapsed / gens:.6f} s")
    else:
        final, _ = run_simulation(grid, generations=gens, pause=1.0, benchmark=False)

    # Mostrar estado final si la matriz es pequeña
    if rows <= 50 and cols <= 50:
        print("\nEstado final:")
        print(grid_to_str(final))

if __name__ == "__main__":
    try:
        if sys.stdin.isatty():
            simple_interface_demo()
        else:
            # Demo no interactiva: modo benchmark (sin prints intermedios)
            print("Demo no interactiva (benchmark) ejemplo 10x20 por 6 generaciones.\n")
            demo_grid = random_grid(10, 20, prob_alive=0.25, seed=42)
            print("Estado inicial:")
            print(grid_to_str(demo_grid))
            final, elapsed = run_simulation(demo_grid, generations=6, pause=0.0, benchmark=True)
            print(f"\nEstado final:")
            print(grid_to_str(final))
            print(f"\nTiempo de cómputo demo: {elapsed:.6f} segundos")
    except Exception as e:
        print("Error al ejecutar la demo:", e)
