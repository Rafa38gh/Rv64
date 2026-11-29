"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
import ir as I

BRANCHES = (I.Beq, I.Bne, I.Blt, I.Bge, I.Beqz, I.Bnez)
TERMINATORS = BRANCHES + (I.Jump, I.Return)

def build_cfg(function):
    instructions = function.instructions    
    n = len(instructions)

    if n == 0:
        return CFG(function=function, blocks={}, entry=None)    # Função vazia

    leaders = {0}
    label_index = {}

    # Líderes
    for i, ins in enumerate(instructions):
        if isinstance(ins, I.LabelInstr):
            leaders.add(i)
            label_index[ins.label] = i

        if isinstance(ins, TERMINATORS) and i + 1 < n:
            leaders.add(i + 1)

    # Criar blocos
    starts = sorted(leaders)
    blocks = {}

    for k, start in enumerate(starts):
        stop = starts[k + 1] if k + 1 < len(starts) else n
        blocks[start] = BasicBlock(start=start, stop=stop)

    # Sucessores
    for start, block in blocks.items():
        last = instructions[block.stop - 1]
        following = block.stop if block.stop < n else None

        if isinstance(last, BRANCHES):              # Branch
            succ = {label_index[last.target]}

            if following is not None:
                succ.add(following)
        elif isinstance(last, I.Jump):              # Jump
            succ = {label_index[last.target]}
        elif isinstance(last, I.Return):            # Return
            succ = set()
        else:
            succ = {following} if following is not None else set()
        block.successors = succ

        for s in block.successors:
            blocks[s].predecessors.add(start)

    return CFG(function, blocks, entry=0)
    