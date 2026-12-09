"""Fast shortest-path solver for batches of grid mazes.

Reads the batch from the single file in $MAKEFUN_INPUT_DIR (or /input)
and writes one answer line per maze to $MAKEFUN_OUTPUT_DIR (or
/output), using the same file stem with a .out suffix. Standard
input/output are not used.

Each maze is solved with a bidirectional breadth-first search over a
flat grid padded with walls, so neighbours are plain integer offsets
and no bounds checks are needed in the hot loop.
"""

import os

# Bytes translation for a maze row: '#' (wall) becomes 3, every other
# cell ('.', 'S', 'E') becomes 0 (open). Index 35 is '#'.
_TABLE = bytes(bytearray(256))
_TABLE = _TABLE[:35] + b"\x03" + _TABLE[36:]


def _solve_maze(rows, r, c):
    """Shortest S-to-E path length for one maze, or -1 if unreachable."""
    width = c + 2
    grid_a = bytearray(b"\x03") * ((r + 2) * width)
    start = -1
    goal = -1
    for i, row in enumerate(rows):
        base = (i + 1) * width + 1
        grid_a[base:base + c] = row.translate(_TABLE)
        j = row.find(b"S")
        if j >= 0:
            start = base + j
        j = row.find(b"E")
        if j >= 0:
            goal = base + j
    grid_b = bytearray(grid_a)
    dist_b = [0] * len(grid_a)
    grid_a[start] = 1
    grid_b[goal] = 2
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    # Two searches grow towards each other, one layer at a time, taking
    # turns. Only the start side looks for a meeting: a cell it reaches
    # that the goal side already reached gives a candidate path, and the
    # smallest candidate in the first layer with any meeting is the
    # shortest path. If either side runs out of cells first, the goal is
    # unreachable -- and when the goal sits in a small pocket, the goal
    # side runs out almost at once, which settles the maze cheaply.
    while front_a and front_b:
        depth_a += 1
        nxt = []
        ap = nxt.append
        for cur in front_a:
            nb = cur - 1
            if not grid_a[nb]:
                grid_a[nb] = 1
                ap(nb)
            nb = cur + 1
            if not grid_a[nb]:
                grid_a[nb] = 1
                ap(nb)
            nb = cur - width
            if not grid_a[nb]:
                grid_a[nb] = 1
                ap(nb)
            nb = cur + width
            if not grid_a[nb]:
                grid_a[nb] = 1
                ap(nb)
        front_a = nxt
        best = -1
        for cell in front_a:
            if grid_b[cell] == 2:
                cand = depth_a + dist_b[cell]
                if best < 0 or cand < best:
                    best = cand
        if best >= 0:
            return best
        depth_b += 1
        nxt = []
        ap = nxt.append
        for cur in front_b:
            nb = cur - 1
            if not grid_b[nb]:
                grid_b[nb] = 2
                dist_b[nb] = depth_b
                ap(nb)
            nb = cur + 1
            if not grid_b[nb]:
                grid_b[nb] = 2
                dist_b[nb] = depth_b
                ap(nb)
            nb = cur - width
            if not grid_b[nb]:
                grid_b[nb] = 2
                dist_b[nb] = depth_b
                ap(nb)
            nb = cur + width
            if not grid_b[nb]:
                grid_b[nb] = 2
                dist_b[nb] = depth_b
                ap(nb)
        front_b = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isfile(in_dir):
        in_path = in_dir
    else:
        in_path = None
        for name in os.listdir(in_dir):
            path = os.path.join(in_dir, name)
            if os.path.isfile(path):
                in_path = path
                break
    with open(in_path, "rb") as f:
        data = f.read()
    toks = data.split()
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + r]
        pos += r
        answers.append(str(_solve_maze(rows, r, c)))
    stem = os.path.splitext(os.path.basename(in_path))[0]
    out_path = os.path.join(out_dir, stem + ".out")
    with open(out_path, "wb") as f:
        f.write("\n".join(answers).encode())
        f.write(b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
