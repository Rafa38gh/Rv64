"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness

def allocate(graph, registers=REGISTERS, *, trace=None):
    k = len(registers)

    active = list(graph)
    degree = {v: len(graph[v]) for v in graph}
    removed = set()
    stack = []

    #simplify
    while len(stack) < len(graph):
        candidates = [v for v in active if v not in removed]
        low = next((v for v in candidates if degree[v] < k), None)
        if low is not None:
            node, potential = low, False
        else:
            node, potential = max(candidates, key=lambda v: degree[v]), True
        removed.add(node)
        stack.append(node)

        if trace is not None:
            trace.append((node, potential))

        for n in graph[node]:
            if n not in removed:
                degree[n] -= 1

    # select
    allocation = {}

    for node in reversed(stack):
        used = {allocation[n] for n in graph[node] if n in allocation}
        free = next((r for r in registers if r not in used), None)
        allocation[node] = free
    return allocation

