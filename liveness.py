"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness, InstructionLiveness
from ir import uses, defs

def _block_summary(instructions, block):
    use, define = set(), set()

    for ins in instructions[block.start:block.stop]:
        use |= uses(ins) - define
        define |= defs(ins)
    return use, define


def solve_liveness(cfg):
    instructions = cfg.function.instructions
    summaries = {b: _block_summary(instructions, blk) for b, blk in cfg.blocks.items()} # USE e DEF
    live_in = {b: set() for b in cfg.blocks}
    live_out = {b: set() for b in cfg.blocks}

    order = sorted(cfg.blocks, reverse=True)
    changed = True

    while changed:
        changed = False
        for b in order:
            out = set()
            for s in cfg.blocks[b].successors:
                out |= live_in[s]
            use, define = summaries[b]
            new_in = use | (out - define)

            if out != live_out[b] or new_in != live_in[b]:
                live_out[b], live_in[b] = out, new_in
                changed = True
    return Liveness(live_in, live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorne os conjuntos antes e depois de cada instrução."""
    instructions = cfg.function.instructions
    before, after = {}, {}

    for b, block in cfg.blocks.items():
        live = set(liveness.live_out[b])
        for i in range(block.stop - 1, block.start - 1, -1):
            ins = instructions[i]
            after[i] = set(live)
            live = uses(ins) | (live - defs(ins))
            before[i] = set(live)
    return InstructionLiveness(before, after)