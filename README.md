# Jane Street Puzzle — December 2026: *Shadowboxing*

Walkthrough, visual breakdowns, and reproducible solvers for the December 2026 Jane Street puzzle, [**Shadowboxing**](https://www.janestreet.com/puzzles/shadowboxing-index/) ([PDF](https://www.janestreet.com/static/pdfs/puzzles/dec-2026.pdf) · [Official Solution](https://www.janestreet.com/puzzles/shadowboxing-solution/)).

> **Final Answer:** **`GOOD-BYE, LEADERBOARD!`**

---

## 1. Reading the Clues

Unlike most monthly Jane Street puzzles, *Shadowboxing* comes with no written rules on the puzzle page—only a title, a photograph of five colored grids with two handwritten sticky notes, and a link to a five-page PDF.

![Puzzle page showing the 4old1new tooltip on the PDF link](image.png)

Before touching a single grid, three small clues on the page tell us almost everything we need to know:

1. **The hidden hover text (`4old1new`):** Hovering your mouse over the PDF link (*"here"*) pops up the tooltip **`4old1new`**.
2. **The two sticky notes:**
   > *"time marches on; to finish out the year, here's a bumper crop of extra puzzle... — here's a mix of old ideas and new ones; when combined they reveal a short phrase."*
3. **The title (*Shadowboxing*):** A clever double meaning that hints at both halves of the solve:
   - One of the sheets literally folds into a **box**, and the four solved sheets cast **shadows** that cover up parts of the fifth grid.
   - Whatever symbols stay visible on the fifth grid are read by looking at the horizontal and vertical **shadows** they cast—turning them into Morse code.

Put **`4old1new`** together with *"a mix of old ideas and new ones; when combined they reveal a short phrase"*, and the plan clicks into place: **four** of the grids reuse rules from past puzzles in the [Jane Street archive](https://www.janestreet.com/puzzles/archive/), while **one** grid is brand new and combines the other four to reveal the final phrase.

At a glance, the first four sheets (Blue, Green, Pink, Orange) look like familiar Jane Street grid puzzles, while the **Yellow 11×11 grid**—packed with horizontal and vertical bars, dots, solid black squares, punctuation marks, and a handful of numbers inside four thick-bordered sections—immediately stands out as the "1 new" puzzle that brings everything together. Even *"bumper crop"* is a pun on cutting paper, nodding to the paper-folding puzzle in Orange.

---

## 2. Identifying and Solving the Four Old Puzzles

Once we match each of the four sheets to its original rules from the archive, we can solve all four grids—and verify that each one has **only one possible answer**—using Python constraint-solving scripts (written with AI assistance using Google's OR-Tools solver to test candidate archive rules and search for solutions):

| Sheet | Size | Past Puzzle | Original Date | Shaded / Box Squares |
| --- | :---: | --- | --- | :---: |
| 🔵 **Blue** | 17×17 | *Spiral Region* | September 2018 | 144 |
| 🟢 **Green** | 13×13 | *It's Symmetric 2* | July 2021 | 114 |
| 🩷 **Pink** | 12×12 | *Choco Banana* | July 2023 | 68 |
| 🟠 **Orange** | 16×16 | *Shut the Box* | November 2025 | 112 |

*(Throughout this writeup, grid coordinates `(row, col)` count from `0` starting at the top-left corner to match the code.)*

---

### Blue (17×17) — *Spiral Region* (Sep 2018)

- **Rules:** Shade squares in the grid so that:
  1. All shaded squares connect edge-to-edge (up, down, left, or right—not diagonally) as one unbroken piece.
  2. The shaded pattern looks identical if you rotate the entire grid a quarter-turn (`90°`) around its center square.
  3. Every thick-bordered region contains the exact same number of shaded squares.
- **How it solves ([`solvers/solve_blue.py`](solvers/solve_blue.py)):** The grid is split into 24 outlined regions. The solver enforces the `90°` symmetry and equal-count rules, and whenever it finds a pattern that splits into disconnected islands, it rules that pattern out and keeps searching. Testing every possible count from 1 to 6 shaded squares per region shows that only **6 per region** (`144` shaded squares total) works—and it has exactly one solution.

![Blue Spiral Region solving visualization](images/solve_blue.png)

**ASCII Solution** (`#` = shaded, `.` = blank):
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

- **Rules:** Shade one unbroken shape (connected edge-to-edge) that is symmetric—either mirror-symmetric or symmetric when rotated. Every numbered square must be shaded. Look out from a numbered square in all four straight directions (up, down, left, right) and count how many shaded squares stretch out in a row before hitting a blank square or the edge (not counting the numbered square itself). Multiply the non-zero counts together—that must equal the number in the square. For example, the **`30`** near the top left sees `10` shaded squares to its right and `3` below it (`10 × 3 = 30`).
- **How it solves ([`solvers/solve_green.py`](solvers/solve_green.py)):** The solver checks every possible mirror line and rotation center alongside the number rules, rejecting any disconnected answers until one unbroken shape remains. It turns out the entire leftmost column (column 0) stays completely blank, so the shaded shape is symmetric when rotated upside-down (`180°`) around the seam between columns 6 and 7 in the middle row—yielding a single unique solution of `114` shaded squares.

![Green It's Symmetric 2 solving visualization](images/solve_green.png)

**ASCII Solution** (`#` = shaded, `.` = blank):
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

- **Ruling out look-alike puzzles:** Because Pink is just a plain grid of numbers with no extra markings, it is tempting to try other pure-number puzzles from the archive first—such as *It's Symmetric!* (Mar 2018) or *It's a Metric, Too* (Oct 2026). A quick spot check rules out *It's a Metric, Too* right away: in that puzzle, a **`1`** must sit directly next to a 1-square "capitol" (distance 0), which would mean every other square touching that capitol also has to be `1` or smaller. Look at the `1` near the bottom right (`row 10, col 9`): every square next to it touches a clue of `3` or larger (`4, 3, 3, 8`), so there is nowhere for that capitol to go. The `1` near the top (`row 0, col 6`) hits the exact same dead end.
- **Rules (*Choco Banana*):** Shade squares so that every connected group of **shaded** squares forms a clean rectangle, while every connected group of **blank** squares is **not** a rectangle. Every number tells you the exact total number of squares in its group (whether that group is shaded or blank).
- **How it solves ([`solvers/solve_pink.py`](solvers/solve_pink.py)):** A neat geometric shortcut makes this fast: a shaded group is guaranteed to be a solid rectangle if and only if no `2×2` square anywhere in the grid forms an L-shape of 3 shaded squares and 1 blank square. Clues of `1` or `2` must automatically be shaded (since a 1-square or 2-square group is always a rectangle!). The solver lists every valid shaded rectangle for each clue and rejects any candidate where a blank group accidentally forms a rectangle or has the wrong size, landing on a single unique answer: **14 shaded rectangles** (`68` squares) and **8 blank non-rectangles** (`76` squares).

![Pink Choco Banana solving visualization](images/solve_pink.png)

**ASCII Solution** (`#` = shaded rectangle, `.` = blank non-rectangle):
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

- **Rules:** Imagine cutting away pieces from the outer edges of the paper so that the leftover sheet stays in one connected piece (with no holes punched inside it) and folds along the grid lines into a completely closed rectangular box with no overlapping flaps:
  - **Arrow squares** are cut away and point toward the nearest box square(s) along their row and column (multiple arrows mean a tie).
  - **Numbered squares** stay on the box and count how many box squares sit in the `3×3` neighborhood around them—like a chess king's move, including their own square.
  - **Grey circles** must land directly opposite each other on opposite faces of the folded box.
  - **Grey squares** must land right next to another grey square on the same face.
- **How it solves ([`solvers/solve_orange.py`](solvers/solve_orange.py), [`orange_grid.py`](solvers/orange_grid.py), [`fold.py`](solvers/fold.py)):** The solver enforces all arrow and `3×3`-count clues first, then tests each candidate with a 3D box-folding simulator (`fold.py`)—ruling out any shape that splits apart, leaves an interior hole, or fails to fold cleanly. Searching until no possibilities remain confirms one unique answer: a closed **`4×4×5` box** (`112` box squares across six faces `A–F`, `144` squares cut away), with opposite grey circles (`2○↔3○` on `C↔D`, `5○↔4○` on `A↔F`) and all four grey-square pairs sitting side-by-side on their faces (`7□–4□` on `A`, `7□–3□` on `D`, `5□–5□` on `E`, `2□–8□` on `F`).

![Orange Shut the Box solving visualization and 3D folded 4x4x5 box](images/solve_orange.png)

**ASCII Solution** (`A–F` = the six faces of the folded box, where `C/D` are the `4×4` ends and `A/F`, `B/E` are the `4×5` sides; `+` = cut arrow square; `.` = cut empty square):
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

## 3. Cracking the Yellow Sheet (11×11)

Yellow is an `11×11` grid whose thick black dividers carve it into **four 30-square sections** arranged in a pinwheel around a single isolated **`1×1` center dot** at `(5, 5)`:

- **Top-left:** `5` wide × `6` tall (`rows 0–5, cols 0–4`)
- **Top-right:** `6` wide × `5` tall (`rows 0–4, cols 5–10`)
- **Bottom-left:** `6` wide × `5` tall (`rows 6–10, cols 0–5`)
- **Bottom-right:** `5` wide × `6` tall (`rows 5–10, cols 6–10`)

Inside are 53 marked squares: `18` horizontal bars (`—`), `13` vertical bars (`│`), `6` centered dots (`·`), `5` solid black squares (`■`), `8` numbers (`7, 21` in top-left; `8, 1, 9` in top-right; `7, 3, 20` in bottom-left; none in bottom-right), and `3` punctuation marks (`-`, `,`, `.`).

### Step 1: Using the numbers as anchors

Four subgrids naturally suggest placing one solved puzzle on each section—and Yellow's printed numbers tell us *exactly* how they line up. Notice that the bottom-left numbers (`20`, `3`, `7`) add up to `30` (the size of each subgrid!), while the top-left numbers (`7`, `21`) look right at home on Green.

Even though those spots are blank on the original Green and Pink sheets, once Green and Pink are solved, every shaded square on them has a value under that puzzle's rules. Checking those values against Yellow's printed numbers locks two corners in right away—**without rotating or flipping either sheet**:

- **Green's bottom-right `5×6` corner** (`rows 7–12, cols 8–12`) placed on Yellow's **top-left**: the two squares landing on Yellow's `7` and `21` have *It's Symmetric 2* visibility products of **`7`** (`7 up × 1 down`) and **`21`** (`7 left × 3 right`).
- **Pink's top-right `6×5` corner** (`rows 0–4, cols 6–11`) placed on Yellow's **bottom-left**: the three squares landing on Yellow's `7`, `3`, and `20` sit inside *Choco Banana* shaded rectangles of sizes **`7`** (`7×1`), **`3`** (`3×1`), and **`20`** (`4×5`).

That immediately reveals the physical layout: all four upright sheets **fan outward from Yellow's center**, overlapping Yellow only at their innermost corners!

*(As a neat Easter egg, the numbers also echo the archive dates: Green's `7` and `21` match **7/21** for July 2021, and Blue's three covered numbers in the top-right—`9, 1, 8` reading outward from the center—echo **9/18** for September 2018 while sitting directly opposite Pink's three numbers across the center.)*

![All four solved sub-puzzles arranged around Yellow's center with extracted corners boxed](images/four_solved_corners.png)

### Step 2: Checking all 24 ways to place the four corners

Once we know each sheet overlaps Yellow by its inner corner without rotating, there are only **24 possible ways** (`4 × 3 × 2 × 1`) to assign the four sheets to Yellow's four sections. Testing all 24 programmatically—where every shaded square (or box square on Orange) acts like an opaque shadow that hides whatever sits underneath, while the central dot stays uncovered—leaves **only one** layout that hides all eight numbers while leaving all three punctuation marks (`-`, `,`, `.`) visible:

| Yellow Section | Solved Puzzle | Corner Used | Size (W×H) |
| --- | --- | --- | :---: |
| 🟢 Top-left | *It's Symmetric 2* | Bottom-right (`rows 7–12, cols 8–12`) | 5×6 |
| 🔵 Top-right | *Spiral Region* | Bottom-left (`rows 12–16, cols 0–5`) | 6×5 |
| 🩷 Bottom-left | *Choco Banana* | Top-right (`rows 0–4, cols 6–11`) | 6×5 |
| 🟠 Bottom-right | *Shut the Box* | Top-left (`rows 0–5, cols 0–4`) | 5×6 |

As a nice extra confirmation, this exact layout also hides every centered dot (`·`) *except* the deliberately isolated center dot at `(5, 5)`, hiding 26 decoy marks and leaving 27 visible marks behind.

| Top-Left (`5×6`) ← Green Bottom-Right | Top-Right (`6×5`) ← Blue Bottom-Left |
| :---: | :---: |
| ![Green bottom-right 5x6 corner](images/corner_green.png) | ![Blue bottom-left 6x5 corner](images/corner_blue.png) |

| Bottom-Left (`6×5`) ← Pink Top-Right | Bottom-Right (`5×6`) ← Orange Top-Left |
| :---: | :---: |
| ![Pink top-right 6x5 corner](images/corner_pink.png) | ![Orange top-left 5x6 corner](images/corner_orange.png) |

---

## 4. Overlaying on Yellow & Reading the Shadows (Morse Code)

Laying those four shaded corners over Yellow hides all the numbers and decoy marks, leaving 27 sharp black symbols on white squares:

![Yellow 11x11 overlaid with the four colored corner masks and Morse code readout](images/yellow_overlay.png)

Now comes the second half of the title **Shadowboxing**. Picture shining a flashlight sideways across each row—or straight down each column—and looking at the shadow each symbol casts:

| Symbol | Reading across a row (horizontal) | Reading down a column (vertical) | Why? |
| :---: | :---: | :---: | --- |
| `—` | Dash (`-`) | Dot (`.`) | Long left-to-right, thin end-on |
| `│` | Dot (`.`) | Dash (`-`) | Thin end-on, long top-to-bottom |
| `■` | Dash (`-`) | Dash (`-`) | Wide in both directions |
| `·` | Dot (`.`) | Dot (`.`) | Tiny in both directions |

### Rows first (and catching a clever false ending)

Read left-to-right one row at a time, converting each row's visible symbols into Morse code (dots `.` and dashes `-`), while keeping standalone `-` and `,` as regular punctuation and treating the completely blank row 9 as a space between words:

- At first glance, if you treat the period `.` in the bottom-right corner `(10, 10)` as a literal period ending a sentence and decode row 10's `│ — │` as `.-.` (`R`), the rows seem to say **`GOOD-BYE, R.`**
- That feels oddly abrupt—until you realize the period doubles as the fourth Morse dot in row 10 (`│ — │ .` → `.-..` = **`L`**), turning the row readout into **`GOOD-BYE, L`**.

| Row | Visible marks | Morse code | Result |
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

Now switch direction and read top-to-bottom down each of the 11 columns, swapping `—` and `│` (while the tiny hyphen `-` and comma `,` both count as dots). The first ten columns spell **`EADERBOARD`**, and the final column has a vertical stroke `│` sitting directly above the period `.`—literally drawing an exclamation mark **`!`**:

| Column | Visible marks | Morse code | Result |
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

Put rows and columns together and you get the full message:

> ## **GOOD-BYE, LEADERBOARD!**

Every single visible mark—including the isolated center dot, the solid squares, and all three punctuation marks—works across both directions, tying straight back to the opening sticky note (*"time marches on; to finish out the year…"*), as Jane Street's playful farewell to its monthly puzzle leaderboard.

---

## 5. Repository Files & Reproducible Verification

```text
.
├── README.md                    # This writeup
├── image.png                    # Puzzle page screenshot showing the 4old1new tooltip
├── shadowboxing.py              # Zero-dependency Python 3 verification & Morse decoder
├── shadowboxing.html            # Standalone SVG diagram
├── solvers/
│   ├── solve_blue.py            # Blue (Spiral Region) solver (24 regions built in)
│   ├── solve_green.py           # Green (It's Symmetric 2) solver (25 clues built in)
│   ├── solve_pink.py            # Pink (Choco Banana) solver (30 clues built in)
│   ├── orange_grid.py           # Orange (Shut the Box) clues
│   ├── fold.py                  # 3D box-folding simulator for Orange
│   └── solve_orange.py          # Orange solver + 3D fold checker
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

All four sub-puzzle solvers are completely self-contained (all grid clues live directly in the Python files) and only need Python 3 and Google's [`ortools`](https://developers.google.com/optimization) library:

```bash
pip install ortools

python3 solvers/solve_blue.py
python3 solvers/solve_green.py
python3 solvers/solve_pink.py
python3 solvers/solve_orange.py   # finds the 4×4×5 box at iter 505; finishes uniqueness check at iter 1,388
```

The final verification script (`shadowboxing.py`) needs no extra packages at all—just Python 3. It tests all 24 upright corner placements, confirms `GBPO` is the only valid layout, and prints the full row and column Morse decode:

```bash
python3 shadowboxing.py
```
