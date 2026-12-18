"""Choco Banana solver for the Pink 12x12 sheet (OR-Tools CP-SAT).

Partitions the grid into shaded rectangles and unshaded non-rectangles so that
every numbered cell belongs to a connected component of its given area.
Uses exact rectangle enumeration for shaded clues plus lazy cuts for unshaded
rectangles and unshaded clue sizes.
"""
from collections import deque
from ortools.sat.python import cp_model

R, C = 12, 12
CLUES = [
    (0, 1, 8), (0, 3, 8), (0, 6, 1), (0, 8, 16),
    (1, 2, 4), (1, 5, 4), (1, 7, 3),
    (2, 1, 4), (2, 3, 11), (2, 11, 7),
    (3, 0, 4), (3, 10, 16),
    (4, 4, 20),
    (5, 9, 6), (5, 11, 7),
    (6, 0, 9), (6, 2, 20),
    (7, 7, 8),
    (8, 1, 1), (8, 11, 8),
    (9, 0, 3), (9, 8, 4), (9, 10, 3),
    (10, 4, 8), (10, 6, 9), (10, 9, 1),
    (11, 3, 7), (11, 5, 7), (11, 8, 3), (11, 10, 8),
]


def solve_choco(rows, cols, clues, max_sols=10, time_limit=60.0):
    model = cp_model.CpModel()
    x = [[model.NewBoolVar(f"x_{r}_{c}") for c in range(cols)] for r in range(rows)]

    # 1. Every shaded component is a rectangle <=> no 2x2 has exactly 3 shaded cells
    for r in range(rows - 1):
        for c in range(cols - 1):
            a, b, d, e = x[r][c], x[r][c + 1], x[r + 1][c], x[r + 1][c + 1]
            model.AddBoolOr([a.Not(), b.Not(), d.Not(), e])
            model.AddBoolOr([a.Not(), b.Not(), d, e.Not()])
            model.AddBoolOr([a.Not(), b, d.Not(), e.Not()])
            model.AddBoolOr([a, b.Not(), d.Not(), e.Not()])

    # 2. Eagerly forbid small unshaded rectangles (area <= 6)
    for r0 in range(rows):
        for c0 in range(cols):
            for h in range(1, rows - r0 + 1):
                for w in range(1, cols - c0 + 1):
                    if h * w > 6:
                        continue
                    lits = [x[r][c] for r in range(r0, r0 + h) for c in range(c0, c0 + w)]
                    for c in range(c0, c0 + w):
                        if r0 > 0:
                            lits.append(x[r0 - 1][c].Not())
                        if r0 + h < rows:
                            lits.append(x[r0 + h][c].Not())
                    for r in range(r0, r0 + h):
                        if c0 > 0:
                            lits.append(x[r][c0 - 1].Not())
                        if c0 + w < cols:
                            lits.append(x[r][c0 + w].Not())
                    model.AddBoolOr(lits)

    clue_map = {(r, c): k for r, c, k in clues}

    # 3. For each clue, enumerate all valid shaded rectangles of area k containing it
    for r, c, k in clues:
        if k <= 2:
            model.Add(x[r][c] == 1)
        rects = []
        for h in range(1, k + 1):
            if k % h != 0:
                continue
            w = k // h
            if h > rows or w > cols:
                continue
            for r0 in range(max(0, r - h + 1), min(r + 1, rows - h + 1)):
                for c0 in range(max(0, c - w + 1), min(c + 1, cols - w + 1)):
                    if any(
                        (rr, cc) in clue_map and clue_map[(rr, cc)] != k
                        for rr in range(r0, r0 + h)
                        for cc in range(c0, c0 + w)
                    ):
                        continue
                    rv = model.NewBoolVar(f"rect_{r}_{c}_{r0}_{c0}_{h}_{w}")
                    for rr in range(r0, r0 + h):
                        for cc in range(c0, c0 + w):
                            model.AddImplication(rv, x[rr][cc])
                    for cc in range(c0, c0 + w):
                        if r0 > 0:
                            model.AddImplication(rv, x[r0 - 1][cc].Not())
                        if r0 + h < rows:
                            model.AddImplication(rv, x[r0 + h][cc].Not())
                    for rr in range(r0, r0 + h):
                        if c0 > 0:
                            model.AddImplication(rv, x[rr][c0 - 1].Not())
                        if c0 + w < cols:
                            model.AddImplication(rv, x[rr][c0 + w].Not())
                    rects.append(rv)
        if rects:
            model.Add(sum(rects) == x[r][c])
        else:
            model.Add(x[r][c] == 0)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 8

    sols = []
    rounds = 0
    while len(sols) < max_sols:
        rounds += 1
        status = solver.Solve(model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        grid = [[solver.Value(x[r][c]) for c in range(cols)] for r in range(rows)]

        # Find unshaded connected components
        comp_id = [[-1] * cols for _ in range(rows)]
        comps = []
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 0 and comp_id[r][c] == -1:
                    q = deque([(r, c)])
                    cid = len(comps)
                    comp_id[r][c] = cid
                    cells, border = [], set()
                    while q:
                        cr, cc = q.popleft()
                        cells.append((cr, cc))
                        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            nr, nc = cr + dr, cc + dc
                            if 0 <= nr < rows and 0 <= nc < cols:
                                if grid[nr][nc] == 0:
                                    if comp_id[nr][nc] == -1:
                                        comp_id[nr][nc] = cid
                                        q.append((nr, nc))
                                else:
                                    border.add((nr, nc))
                    comps.append((cells, border))

        cuts = 0
        # Forbid unshaded rectangles
        for cells, border in comps:
            rs = [r for r, _ in cells]
            cs = [c for _, c in cells]
            if (max(rs) - min(rs) + 1) * (max(cs) - min(cs) + 1) == len(cells):
                model.AddBoolOr([x[r][c] for r, c in cells] + [x[r][c].Not() for r, c in border])
                cuts += 1

        # Enforce unshaded clue areas
        for r, c, k in clues:
            if grid[r][c] == 0:
                cells, border = comps[comp_id[r][c]]
                if len(cells) < k:
                    model.AddBoolOr([x[rr][cc] for rr, cc in cells] + [x[rr][cc].Not() for rr, cc in border])
                    cuts += 1
                elif len(cells) > k:
                    cell_set = set(cells)
                    q = deque([(r, c)])
                    vis = {(r, c): None}
                    sub = []
                    conflict_path = None
                    while q and (len(sub) < k + 1 or conflict_path is None):
                        cr, cc = q.popleft()
                        if len(sub) < k + 1:
                            sub.append((cr, cc))
                        if (cr, cc) != (r, c) and (cr, cc) in clue_map and clue_map[(cr, cc)] != k and conflict_path is None:
                            p, cur = [], (cr, cc)
                            while cur is not None:
                                p.append(cur)
                                cur = vis[cur]
                            conflict_path = p
                            break
                        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            nr, nc = cr + dr, cc + dc
                            if (nr, nc) in cell_set and (nr, nc) not in vis:
                                vis[(nr, nc)] = (cr, cc)
                                q.append((nr, nc))
                    model.AddBoolOr([x[rr][cc] for rr, cc in (conflict_path or sub)])
                    cuts += 1

        if cuts == 0:
            sols.append(grid)
            shaded = sum(sum(row) for row in grid)
            print(f"Solution #{len(sols)} found at round {rounds} ({shaded} shaded cells):")
            for rr in range(rows):
                print("".join("#" if grid[rr][cc] else "." for cc in range(cols)))
            model.AddBoolOr(
                [x[rr][cc].Not() if grid[rr][cc] else x[rr][cc] for rr in range(rows) for cc in range(cols)]
            )

    print(f"Total solutions: {len(sols)} (exhausted after {rounds} rounds)")
    return sols


if __name__ == "__main__":
    solve_choco(R, C, CLUES)
