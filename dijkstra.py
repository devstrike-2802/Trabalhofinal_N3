import sys
import random
import time
import tracemalloc

class Grafo:
    def __init__(self, direcionado=False):
        self.lista = {}
        self.direcionado = direcionado

    def vertice(self, v):
        if v not in self.lista:
            self.lista[v] = []

    def aresta(self, a, b, peso):
        if peso <= 0:
            raise ValueError("O peso deve ser maior que zero.")
        self.vertice(a)
        self.vertice(b)
        self.lista[a].append((b, peso))
        if not self.direcionado:
            self.lista[b].append((a, peso))

    @staticmethod
    def ler(arquivo):
        with open(arquivo, encoding="utf-8") as f:
            linhas = [l.split() for l in f if l.strip() and not l.lstrip().startswith("#")]
        direcionado = False
        if linhas and len(linhas[0]) == 3 and linhas[0][2].upper() in ("D", "ND"):
            direcionado = linhas.pop(0)[2].upper() == "D"
        g = Grafo(direcionado)
        for a, b, p in linhas:
            g.aresta(a, b, float(p))
        return g


def resultado(caminho, custo, visitados, max_estrutura, passos):
    return {"caminho": caminho, "custo": custo, "nos_visitados": visitados,
            "estrutura_maxima": max_estrutura, "passos": passos}


def mostrar(r):
    print("Caminho:", " -> ".join(map(str, r["caminho"])) or "não encontrado")
    print("Custo total:", r["custo"])
    print("Nós visitados:", r["nos_visitados"])
    print("Tamanho máximo da estrutura:", r["estrutura_maxima"])
    print("Passos:", r["passos"])


def gerar_grafo(n, tipo):
    g = Grafo()
    for v in range(n):
        g.vertice(v)
    rng = random.Random(42 + n)
    arestas = set()

    def incluir(a, b):
        par = (min(a, b), max(a, b))
        if a != b and par not in arestas:
            arestas.add(par)
            peso = 1 if tipo == "uniforme" else rng.randint(1, 100)
            g.aresta(a, b, peso)

    for v in range(n - 1):
        incluir(v, v + 1)
    if tipo != "cadeia":
        while len(arestas) < 3 * n:
            incluir(rng.randrange(n), rng.randrange(n))
    return g


def benchmark(algoritmo, nome):
    for tipo in ("uniforme", "variado", "cadeia"):
        print("\\nCenário:", tipo)
        for n in (1000, 10000, 50000):
            g = gerar_grafo(n, tipo)
            tracemalloc.start()
            cpu, real = time.process_time(), time.perf_counter()
            r = algoritmo(g, 0, n - 1)
            cpu = time.process_time() - cpu
            real = time.perf_counter() - real
            _, pico = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            print(f"V={n} | CPU={cpu:.6f}s | Execução={real:.6f}s | "
                  f"Memória={pico/1024:.2f} KB | Visitados={r['nos_visitados']} | "
                  f"Estrutura máx.={r['estrutura_maxima']} | Passos={r['passos']}")


def iniciar(algoritmo, nome):
    args = sys.argv[1:]
    if "--benchmark" in args:
        benchmark(algoritmo, nome)
    elif "--arquivo" in args:
        arquivo = args[args.index("--arquivo") + 1]
        origem = args[args.index("--origem") + 1]
        destino = args[args.index("--destino") + 1]
        g = Grafo.ler(arquivo)
        mostrar(algoritmo(g, origem, destino))
    else:
        g = Grafo()
        dados = [("CampusCentral", "BlocoEngenharia", 3),
                 ("CampusCentral", "BlocoSaude", 12), ("CampusCentral", "DataCenter", 5),
                 ("BlocoEngenharia", "LabIA", 4), ("BlocoEngenharia", "Biblioteca", 6),
                 ("LabIA", "DataCenter", 2), ("LabIA", "ServidorBorda", 8),
                 ("BlocoSaude", "HospitalEscola", 7), ("Biblioteca", "ServidorBorda", 9),
                 ("DataCenter", "ServidorBorda", 4), ("ServidorBorda", "HospitalEscola", 5)]
        for a, b, p in dados:
            g.aresta(a, b, p)
        mostrar(algoritmo(g, "CampusCentral", "HospitalEscola"))

import heapq


def dijkstra(g, origem, destino):
    if origem not in g.lista or destino not in g.lista:
        return resultado([], 0, 0, 0, 0)
    heap, dist, anterior, finalizados = [(0, origem)], {origem: 0}, {origem: None}, set()
    passos, maximo = 0, 1
    while heap:
        custo, atual = heapq.heappop(heap)
        passos += 1
        if atual in finalizados:
            continue
        finalizados.add(atual)
        if atual == destino:
            break
        for vizinho, peso in g.lista[atual]:
            passos += 1
            novo = custo + peso
            if novo < dist.get(vizinho, float("inf")):
                dist[vizinho] = novo
                anterior[vizinho] = atual
                heapq.heappush(heap, (novo, vizinho))
        maximo = max(maximo, len(heap))
    if destino not in dist:
        return resultado([], 0, len(finalizados), maximo, passos)
    caminho, atual = [], destino
    while atual is not None:
        caminho.append(atual)
        atual = anterior[atual]
    caminho.reverse()
    return resultado(caminho, dist[destino], len(finalizados), maximo, passos)


if __name__ == "__main__":
    iniciar(dijkstra, "Dijkstra")
