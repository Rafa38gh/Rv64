"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
import ir as I

def build_interference(cfg, points, ranges):
    graph = {lr: set() for lr in ranges.values()}

    # Criar arestas
    def connect(a, b):
        if a != b:
            graph[a].add(b)
            graph[b].add(a)

    if cfg.entry is not None:
        entry_lrs = list({ranges[cfg.entry, "before", v] for v in points.before[cfg.entry]})

        for x in range(len(entry_lrs)):
            for y in range(x + 1, len(entry_lrs)):
                connect(entry_lrs[x], entry_lrs[y])

    # Interferência das definições
    for i, ins in enumerate(cfg.function.instructions):
        for d in I.defs(ins):
            d_lr = ranges[i, "after", d]
            excluded = {d_lr}

            if isinstance(ins, I.Move):
                excluded.add(ranges[i, "before", ins.src])
            for v in points.after[i]:
                lr = ranges[i, "after", v]
                if lr not in excluded:
                    connect(d_lr, lr)
    return graph
