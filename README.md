# Jane Street Puzzle — December 2026: *Shadowboxing*

Walkthrough, diagrams, and reproducible verification for the December 2026 Jane Street puzzle, [**Shadowboxing**](https://www.janestreet.com/puzzles/current-puzzle/) ([PDF](https://www.janestreet.com/static/pdfs/puzzles/dec-2026.pdf)).

> **Final Answer:** **`GOOD-BYE, LEADERBOARD!`**

---

## 1. Reading the Clues

Unlike most monthly Jane Street puzzles, *Shadowboxing* comes with no written instructions on the puzzle page—only a title, a photograph of five colored grids with two handwritten sticky notes, and a link to a five-page PDF.

![Puzzle page showing the 4old1new tooltip on the PDF link](image.png)

Before solving a single grid, three clues on the page lay out the entire structure:

1. **The hover text (`4old1new`):** Hovering over the PDF link (*"here"*) displays the tooltip **`4old1new`**.
2. **The two sticky notes:**
   > *"time marches on; to finish out the year, here's a bumper crop of extra puzzle... — here's a mix of old ideas and new ones; when combined they reveal a short phrase."*
3. **The title (*Shadowboxing*):** A double clue hinting at both the mechanics and the final extraction:
   - One of the sheets folds into a **box**, and the four solved sheets cast **shadows** (masks) across the fifth grid.
   - The surviving symbols on the fifth grid are read by projecting their horizontal and vertical **shadows** onto an axis as Morse code.

Combining **`4old1new`** with *"a mix of old ideas and new ones; when combined they reveal a short phrase"* tells us that **four** of the grids reuse mechanics from past puzzles in the [Jane Street archive](https://www.janestreet.com/puzzles/archive/), while **one** grid is new and combines the other four into the answer.

Visually, the first four sheets (Blue, Green, Pink, Orange) match familiar Jane Street logic-grid styles, whereas the **Yellow 11×11 grid**—filled with bars, dots, solid black squares, punctuation marks, and a few numbers inside four thick-bordered subgrids—clearly stands out as the "1 new" metapuzzle. Even *"bumper crop"* is a neat pun on cutting paper, nodding to the folding puzzle in Orange.

---

## 2. Identifying and Solving the Four Old Puzzles

Once each sheet's rule set is matched against the archive, each grid can be solved and checked for uniqueness programmatically (using AI-assisted Python / CP-SAT scripts to test candidate archive rules and verify each grid has a unique solution):

| Sheet | Size | Archive Puzzle | Original Date | Shaded / Box Cells |
| --- | :---: | --- | --- | :---: |
| 🔵 **Blue** | 17×17 | *Spiral Region* | September 2018 | 144 |
| 🟢 **Green** | 13×13 | *It's Symmetric 2* | July 2021 | 114 |
| 🩷 **Pink** | 12×12 | *Choco Banana* | July 2023 | 68 |
| 🟠 **Orange** | 16×16 | *Shut the Box* | November 2025 | 112 |

---

### Blue (17×17) — *Spiral Region* (Sep 2018)

- **Rules:** Shade cells so that the shaded set is orthogonally connected, invariant under 90° rotation about the center cell `(8, 8)`, and contains the exact same number of shaded cells in every thick-bordered region.
- **How it solves ([`solvers/solve_blue.py`](solvers/solve_blue.py)):** There are 24 outlined regions. The CP-SAT solver enforces 90° rotational symmetry and equal shaded counts across all 24 regions, adding lazy connectivity cuts whenever a candidate disconnects. Testing every possible per-region quota from 1 to 6 proves that **6 shaded cells per region** (`144` shaded cells total) is the only feasible count, with a unique solution.

![Blue Spiral Region solving visualization](images/solve_blue.png)

**ASCII Solution** (`#` = shaded, `.` = unshaded):
```text
##........##...##
#####.#####...###
.##.####..#.#.##.
....#.....#.#..#.
..###.....######.
#...#.##.##...#..
########.###..##.
.#...###.###..##.
.#.............#.
.##..###.###...#.
.##..###.########
..#...##.##.#...#
.######.....###..
.#..#.#.....#....
.##.#.#..####.##.
###...#####.#####
##...##........##
```

---

### Green (13×13) — *It's Symmetric 2* (Jul 2021)

- **Rules:** Shade an orthogonally connected, symmetric region (rotational or reflectional). Every numbered cell must be shaded, and its number equals the product of the lengths of its nonzero orthogonal shaded runs extending outward from that cell (excluding itself).
- **How it solves ([`solvers/solve_green.py`](solvers/solve_green.py)):** The CP-SAT solver enumerates every candidate mirror line and rotation center alongside the visibility-product clue constraints, adding lazy connectivity cuts on disconnected candidates. Column 0 turns out to be completely empty, shifting the 180° rotational symmetry center to `(r6, c6.5)` and pinning down a unique `114`-cell solution.

![Green It's Symmetric 2 solving visualization](images/solve_green.png)

**ASCII Solution** (`#` = shaded, `.` = unshaded):
```text
..###########
.####.#.....#
.##.#########
..###.##.####
.#.#...####.#
.#.##.##.####
.#.##.##.##.#
.####.##.##.#
.#.####...#.#
.####.##.###.
.#########.##
.#.....#.####
.###########.
```

---

### Pink (12×12) — *Choco Banana* (Jul 2023)

- **Ruling out false matches:** Because Pink is a plain numbered grid with no extra markings, it is tempting to test other pure-number archive puzzles first—such as *It's Symmetric!* (Mar 2018) or *It's a Metric, Too* (Oct 2026). A quick local check rules out *It's a Metric, Too* immediately: the clue `1` at `(10, 9)` would need an orthogonally adjacent `1×1` capitol, forcing every orthogonal neighbor of that capitol to have value `≤ 1`—impossible, since every neighbor of `(10, 9)` touches a clue `≥ 3` (`(9,8)=4`, `(9,10)=3`, `(11,8)=3`, `(11,10)=8`). The exact same contradiction hits `(0, 6) = 1`.
- **Rules (*Choco Banana*):** Every shaded connected component must be a rectangle, every unshaded connected component must *not* be a rectangle, and every numbered cell gives the area of its component (shaded or unshaded).
- **How it solves ([`solvers/solve_pink.py`](solvers/solve_pink.py)):** Locally, forbidding any `2×2` block with exactly 3 shaded cells enforces rectangularity for shaded regions, while clues of `1` (or `2`) are automatically shaded. The CP-SAT solver enumerates valid shaded rectangles for each clue and adds lazy cuts whenever an unshaded component forms a rectangle or violates a clue area, yielding a unique partition into **14 shaded rectangles** (`68` cells) and **8 unshaded non-rectangles** (`76` cells).

![Pink Choco Banana solving visualization](images/solve_pink.png)

**ASCII Solution** (`#` = shaded rectangle, `.` = unshaded non-rectangle):
```text
......#....#
..####.#...#
##.....#...#
##.....#...#
..#####.##.#
..#####.##.#
..#####.##.#
..#####...#.
.#.....##.#.
#.####.##.#.
#.####...#..
#.....###...
```

---

### Orange (16×16) — *Shut the Box* (Nov 2025)

- **Rules:** Cut away groups of cells touching the outer border so that the remaining net is orthogonally connected, has no interior holes, and folds along grid lines into a closed rectangular box with zero overlaps. Arrow cells are cut away and point toward the nearest box cell(s) in their row/column; numbered cells remain on the box and count box cells within one king's move (including themselves); grey circles end up on directly opposite faces; grey squares sit adjacent on the same face.
- **How it solves ([`solvers/solve_orange.py`](solvers/solve_orange.py), [`orange_grid.py`](solvers/orange_grid.py), [`fold.py`](solvers/fold.py)):** The CP-SAT solver enforces all arrow clues (nearest box cells along each row and column) and king's-move counts, then adds lazy cuts to eliminate disconnected nets, interior holes, and shapes that fail the 3D box-folding simulator (`fold.py`). Exhausting the search confirms a single valid solution: a **`4×4×5` closed box** (`112` box cells kept across faces `A–F`, `144` cells cut away), with opposite grey circles (`2○↔3○` on `C↔D`, `5○↔4○` on `A↔F`) and all four grey-square pairs landing adjacent on their respective faces (`7□–4□` on `A`, `7□–3□` on `D`, `5□–5□` on `E`, `2□–8□` on `F`).

![Orange Shut the Box solving visualization and 3D folded 4x4x5 box](images/solve_orange.png)

**ASCII Solution** (`A–F` = folded box faces where `C/D` are the `4×4` ends and `A/F`, `B/E` are the `4×5` sides; `+` = cut arrow cell; `.` = cut empty cell):
```text
+...+..+CFFFF..+
.C....CCC.+.F+..
.C+..+C...C.F..+
BCCC+CCC+CC.....
..+AAEEEEFFF+B+.
.E.+.E...FFF.BB.
.EE...+.EFFF.BBB
+EEE.E.EEF..+B+.
.+E+.EEEEFFFFBBB
.AAAADDDD+..D.+.
.AA..+..D.DDD...
AA.+.DD.D.D..+..
AAA.ADD+..D+...+
+BBBB.....AA.+..
BB+B.+....AAA.+.
B..B..+.+..A...+
```

---

## 3. Cracking the Yellow Metapuzzle (11×11)

Yellow is an `11×11` grid whose thick internal borders divide it into **four 30-cell subgrids** arranged in a pinwheel around an isolated **`1×1` central dot** at `(5, 5)`:

- **Top-left:** `5` wide × `6` tall (`rows 0–5, cols 0–4`)
- **Top-right:** `6` wide × `5` tall (`rows 0–4, cols 5–10`)
- **Bottom-left:** `6` wide × `5` tall (`rows 6–10, cols 0–5`)
- **Bottom-right:** `5` wide × `6` tall (`rows 5–10, cols 6–10`)

Inside are 53 marked cells: `18` horizontal bars (`—`), `13` vertical bars (`│`), `6` centered dots (`·`), `5` solid black squares (`■`), `8` numbers (`7, 21` in TL; `8, 1, 9` in TR; `7, 3, 20` in BL; none in BR), and `3` punctuation marks (`-`, `,`, `.`).

### Step 1: Using the numbers as anchors

The four 30-cell subgrids suggest pairing one solved sheet with each quadrant. Rather than guessing orientations blindly, Yellow's numbers act as built-in anchors: the bottom-left values (`20`, `3`, `7`) sum to `30`, and the top-left values (`7`, `21`) immediately suggest checking Green's visibility products.

Testing derived values from the four solved sheets against Yellow's numbers locks in two quadrants **immediately, with zero rotation or reflection**:

- **Green's bottom-right `5×6` corner** (`rows 7–12, cols 8–12`) placed in Yellow's **top-left**: the cells landing on Yellow's `7` and `21` have *It's Symmetric 2* visibility products of **`7`** (`7 × 1`) and **`21`** (`7 × 3`)—exact unprinted values implied by Green's solution.
- **Pink's top-right `6×5` corner** (`rows 0–4, cols 6–11`) placed in Yellow's **bottom-left**: the cells landing on Yellow's `7`, `3`, and `20` belong to *Choco Banana* shaded rectangles of areas **`7`** (`7×1`), **`3`** (`3×1`), and **`20`** (`4×5`).

That immediately reveals the physical geometry: the four upright sheets **extend outward from Yellow's center**, overlapping Yellow only at their innermost corners!

*(As a neat easter egg, the numbers also nod to the archive dates: Green's `7` and `21` match **7/21** for July 2021, and Blue's three masked numbers in the top-right—`9, 1, 8` reading outward from the center—echo **9/18** for September 2018 while sitting at the exact 180° mirrors of Pink's three numbers.)*

![All four solved sub-puzzles arranged around Yellow's center with extracted corners boxed](images/four_solved_corners.png)

### Step 2: Extracting the four corners & testing all 24 permutations

Programmatically checking all `4! = 24` ways to assign the four upright sheets to the four pinwheel regions (masking every shaded/box cell while leaving the central dot untouched) confirms that **exactly one** layout masks all eight numbers while keeping all three punctuation marks (`-`, `,`, `.`) uncovered:

| Yellow Region | Solved Puzzle | Corner Extracted | Size (W×H) |
| --- | --- | --- | :---: |
| 🟢 Top-left | *It's Symmetric 2* | Bottom-right (`r7–12, c8–12`) | 5×6 |
| 🔵 Top-right | *Spiral Region* | Bottom-left (`r12–16, c0–5`) | 6×5 |
| 🩷 Bottom-left | *Choco Banana* | Top-right (`r0–4, c6–11`) | 6×5 |
| 🟠 Bottom-right | *Shut the Box* | Top-left (`r0–5, c0–4`) | 5×6 |

As an extra confirmation, this unique assignment also masks every centered dot (`·`) *except* the deliberately isolated center cell `(5, 5)`, leaving 27 surviving marks (`26` masked).

| Top-Left (`5×6`) ← Green BR | Top-Right (`6×5`) ← Blue BL |
| :---: | :---: |
| ![Green bottom-right 5x6 corner](images/corner_green.png) | ![Blue bottom-left 6x5 corner](images/corner_blue.png) |

| Bottom-Left (`6×5`) ← Pink TR | Bottom-Right (`5×6`) ← Orange TL |
| :---: | :---: |
| ![Pink top-right 6x5 corner](images/corner_pink.png) | ![Orange top-left 5x6 corner](images/corner_orange.png) |

---

## 4. Overlaying on Yellow & Reading the Shadows (Morse Code)

Overlaying the four corner masks onto Yellow hides every number and decoy mark, leaving 27 crisp surviving symbols:

![Yellow 11x11 overlaid with the four colored corner masks and Morse code readout](images/yellow_overlay.png)

Each surviving 2D mark is decoded by projecting its **1D shadow** onto the reading axis:

| Symbol | Horizontal projection (across rows) | Vertical projection (down columns) |
| :---: | :---: | :---: |
| `—` | Dash (`-`) | Dot (`.`) |
| `│` | Dot (`.`) | Dash (`-`) |
| `■` | Dash (`-`) | Dash (`-`) |
| `·` | Dot (`.`) | Dot (`.`) |

Viewed end-on, a horizontal bar projects as a dot and a vertical bar projects as a dash; a solid square stays wide from both directions, and a dot stays small from both directions.

### Rows first (and catching a clever false ending)

Reading left-to-right one row at a time (treating standalone `-` and `,` as literal punctuation and the blank row 9 as a space):

- Treating the period at `(10, 10)` as literal sentence-ending punctuation and reading row 10's `│ — │` as `.-.` (`R`) initially appears to spell **`GOOD-BYE, R.`**
- That looks suspiciously incomplete—until you realize the period doubles as the fourth Morse dot in row 10 (`│ — │ .` → `.-..` = **`L`**), turning the row readout into **`GOOD-BYE, L`**.

| Row | Surviving marks | Morse | Letter |
| ---: | --- | --- | :---: |
| 0 | `— — │` | `--.` | **G** |
| 1 | `— — —` | `---` | **O** |
| 2 | `— — —` | `---` | **O** |
| 3 | `■ │ │` | `-..` | **D** |
| 4 | `-` | Literal hyphen | **-** |
| 5 | `■ · │ │` | `-...` | **B** |
| 6 | `— │ — —` | `-.--` | **Y** |
| 7 | `│` | `.` | **E** |
| 8 | `,` | Literal comma | **,** |
| 9 | *(empty)* | Space | `␣` |
| 10 | `│ — │ .` | `.-..` | **L** |

**Rows → `GOOD-BYE, L`**

### Columns second

Rotating your point of view to project down the 11 columns swaps `—` and `│` (while the short hyphen `-` and comma `,` both project as dots). The first ten columns spell **`EADERBOARD`**, and the final column has a vertical stroke `│` directly above the period `.`—literally forming an exclamation mark **`!`**:

| Column | Surviving marks | Morse | Letter |
| ---: | --- | --- | :---: |
| 0 | `—` | `.` | **E** |
| 1 | `— │` | `.-` | **A** |
| 2 | `■ — ,` | `-..` | **D** |
| 3 | `—` | `.` | **E** |
| 4 | `— ■ —` | `.-.` | **R** |
| 5 | `│ — — ·` | `-...` | **B** |
| 6 | `│ │ │` | `---` | **O** |
| 7 | `— │` | `.-` | **A** |
| 8 | `— │ —` | `.-.` | **R** |
| 9 | `│ - —` | `-..` | **D** |
| 10 | `│ .` | Literal exclamation mark | **!** |

**Columns → `EADERBOARD!`**

Putting rows and columns together yields the complete phrase:

> ## **GOOD-BYE, LEADERBOARD!**

Every surviving mark—including the deliberately isolated center dot, the solid squares, and all three punctuation marks—works across both axes, tying straight back to the opening sticky note (*"time marches on; to finish out the year…"*).

---

## 5. Repository Files & Reproducible Verification

```text
.
├── README.md                    # This writeup
├── image.png                    # Puzzle page screenshot showing the 4old1new tooltip
├── shadowboxing.py              # Zero-dependency Python 3 meta verification & Morse decode
├── shadowboxing.html            # Interactive standalone SVG diagram
├── solvers/
│   ├── solve_blue.py            # Blue (Spiral Region) CP-SAT solver (24 regions inline)
│   ├── solve_green.py           # Green (It's Symmetric 2) CP-SAT solver (25 clues inline)
│   ├── solve_pink.py            # Pink (Choco Banana) CP-SAT solver (30 clues inline)
│   ├── orange_grid.py           # Orange (Shut the Box) hand-transcribed clues
│   ├── fold.py                  # 3D box-folding simulator for Orange
│   └── solve_orange.py          # Orange CP-SAT + foldability solver
└── images/
    ├── solve_blue.png           # Blue (Spiral Region) solution breakdown
    ├── solve_green.png          # Green (It's Symmetric 2) solution breakdown
    ├── solve_pink.png           # Pink (Choco Banana) solution breakdown
    ├── solve_orange.png         # Orange (Shut the Box) net + 3D folded 4×4×5 box
    ├── four_solved_corners.png  # 2×2 overview showing the four corners meeting at center
    ├── corner_green.png         # Extracted Green bottom-right 5×6 corner
    ├── corner_blue.png          # Extracted Blue bottom-left 6×5 corner
    ├── corner_pink.png          # Extracted Pink top-right 6×5 corner
    ├── corner_orange.png        # Extracted Orange top-left 5×6 corner
    └── yellow_overlay.png       # Final Yellow overlay + Morse row/column readout
```

### Running the solvers

All four sub-puzzle solvers are self-contained (grid clues live inline—no PDF parsing needed) and require only Python 3 and [`ortools`](https://developers.google.com/optimization):

```bash
pip install ortools

python3 solvers/solve_blue.py
python3 solvers/solve_green.py
python3 solvers/solve_pink.py
python3 solvers/solve_orange.py   # finds the 4×4×5 solution at iter 505; exhausts uniqueness at iter 1,388
```

The metapuzzle verification script uses only the Python 3 standard library. It checks all 24 upright corner assignments, confirms that `GBPO` is the unique valid layout, and prints the full row and column Morse decode:

```bash
python3 shadowboxing.py
```
