"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
from ir import VReg, defs

class _UnionFind:
    def __init__(self):
        self.parent = {}

    def add(self, x):               # Cria elemento como grupo sozinho
        self.parent.setdefault(x, x)

    def find(self, x):              # Procura pela raiz
        root = x
        while self.parent[root] != root:
            root = self.parent[root]

        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):          # Junta dois grupos
        ra, rb = self.find(a), self.find(b)

        if ra != rb:
            self.parent[rb] = ra

def build_live_ranges(cfg, points):
    instructions = cfg.function.instructions
    uf = _UnionFind()

    for i, ins in enumerate(instructions):
        for v in points.before.get(i, ()):
            uf.add((i, "before", v))
        for v in points.after.get(i, ()):
            uf.add((i, "after", v))
        for d in defs(ins):
            uf.add((i, "after", d))

    for block in cfg.blocks.values():
        for i in range(block.start, block.stop):
            keep = (points.before[i] & points.after[i]) - defs(instructions[i])

            for v in keep:
                uf.union((i, "before", v), (i, "after", v))
            if i + 1 < block.stop:
                for v in points.after[i] & points.before[i + 1]:
                    uf.union((i, "after", v), (i + 1, "before", v))
        last = block.stop - 1

        for s in block.successors:
            for v in points.after[last] & points.before[s]:
                uf.union((last, "after", v), (s, "before", v))

    # Nomear componentes
    owner = cfg.function.function
    ids, ranges = {}, {}

    for point in uf.parent:
        root = uf.find(point)

        if root not in ids:
            ids[root] = VReg(owner, len(ids))
        ranges[point] = ids[root]
    return ranges
 