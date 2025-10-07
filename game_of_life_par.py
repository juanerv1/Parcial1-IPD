# Game of Life - Versión Paralela con Memoria Compartida
# Interfaz simple para escoger tamaño, generaciones y número de procesos
# Autor: (tu nombre)
# Basado en la versión secuencial simplificada

import numpy as np
import time
from multiprocessing import shared_memory
from concurrent.futures import ProcessPoolExecutor
import sys


# ===============================
# Funciones base del Juego de la Vida
# ===============================

def count_neighbors(grid, r, c, rows, cols):
    cnt = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                cnt += grid[nr, nc]
    return cnt


def worker_process(shm_cur_name, shm_next_name, shape, dtype, start, step):
    """Worker: procesa celdas intercaladas"""
    rows, cols = shape
    shm_cur = shared_memory.SharedMemory(name=shm_cur_name)
    shm_next = shared_memory.SharedMemory(name=shm_next_name)
    cur = np.ndarray(shape, dtype=dtype, buffer=shm_cur.buf)
    nxt = np.ndarray(shape, dtype=dtype, buffer=shm_next.buf)

    total = rows * cols
    for flat in range(start, total, step):
        r = flat // cols
        c = flat % cols
        n = count_neighbors(cur, r, c, rows, cols)
        if cur[r, c] == 1:
            nxt[r, c] = 1 if (n == 2 or n == 3) else 0
        else:
            nxt[r, c] = 1 if n == 3 else 0

    shm_cur.close()
    shm_next.close()
    return True


def print_grid(arr):
    """Imprime la matriz en consola"""
    s = "\n".join("".join("O" if cell else "." for cell in row) for row in arr)
    print(s)


# ===============================
# Lógica principal paralela
# ===============================

def run_parallel_game(rows, cols, generations, nprocs, benchmark=False):
    dtype = np.uint8
    # Crear memoria compartida
    shm_cur = shared_memory.SharedMemory(create=True, size=rows * cols * np.dtype(dtype).itemsize)
    shm_next = shared_memory.SharedMemory(create=True, size=rows * cols * np.dtype(dtype).itemsize)
    cur = np.ndarray((rows, cols), dtype=dtype, buffer=shm_cur.buf)
    nxt = np.ndarray((rows, cols), dtype=dtype, buffer=shm_next.buf)

    # Inicialización aleatoria con 25% de celdas vivas
    cur[:] = (np.random.rand(rows, cols) < 0.25).astype(dtype)

    if rows<=50 or cols <=50:
        print("\nEstado inicial:")
        print_grid(cur)

    with ProcessPoolExecutor(max_workers=nprocs) as executor:
            for gen in range(1, generations + 1):
                futures = [
                    executor.submit(worker_process, shm_cur.name, shm_next.name, (rows, cols), dtype, p, nprocs)
                    for p in range(nprocs)
                ]
                for f in futures:
                    f.result()

                # Solo imprimir y pausar si no estamos en modo benchmark
                if not benchmark:
                    print(f"\nGeneración {gen}:")
                    print_grid(nxt)
                    time.sleep(1.0)

                shm_cur, shm_next = shm_next, shm_cur
                cur, nxt = nxt, cur

    print("\nSimulación finalizada.")

    if rows<=50 or cols <=50:
        print("\nEstado final:")
        print_grid(cur)

    shm_cur.close()
    shm_cur.unlink()
    shm_next.close()
    shm_next.unlink()


# ===============================
# Interfaz sencilla
# ===============================

def simple_interface():
    print("=== Juego de la Vida (Paralelo con Memoria Compartida) ===\n")

    try:
        rows = int(input("Filas (ej. 20): ") or "20")
        cols = int(input("Columnas (ej. 40): ") or "40")
    except Exception:
        print("Entrada no válida. Usando 20x40 por defecto.")
        rows, cols = 20, 40

    generations = int(input("Número de generaciones a simular (ej. 10): ") or "10")
    nprocs = int(input("Número de procesos (núcleos a usar, ej. 4): ") or "4")

    start = time.time()
    run_parallel_game(rows, cols, generations, nprocs, benchmark=True)
    end = time.time()

    print(f"Tiempo total (benchmark): {end - start:.3f} segundos")




# ===============================
# Punto de entrada
# ===============================

if __name__ == "__main__":
    try:
        if sys.stdin.isatty():
            simple_interface()
        else:
            # Demo automática para entornos no interactivos (como Colab)
            print("Demo automática (10x20, 6 generaciones, 4 procesos)\n")
            run_parallel_game(10, 20, 6, 4)
    except Exception as e:
        print("Error:", e)
