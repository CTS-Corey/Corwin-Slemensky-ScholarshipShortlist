# Merge Sort: Scholarship Applicant Ranker

A Gradio app that scores scholarship applicants (GPA, volunteer hours, essay score), sorts them from highest to lowest with a **hand-written merge sort**, and animates every merge step so a non-expert can follow the ranking. It shows the **top N** and the **full ranking**.

## Demo video/gif/screenshot of test

> **Add your screenshots or GIF here before submitting**, for example:
>
> ![Start screen](screenshots/start.png)
> ![Mid-merge step (blue and purple groups)](screenshots/merge_step.png)
> ![Final result, top 3 in green](screenshots/final_top3.png)

### What the user sees (colour legend)

| Colour      | Meaning                                    |
|-------------|--------------------------------------------|
| Grey bar    | Applicant not involved in the current step |
| Blue bars   | **Left** sorted group about to be merged   |
| Purple bars | **Right** sorted group about to be merged  |
| Green bars  | Final **top N** applicants (last frame)    |

- Bar length = the applicant's score; the number on the left = current position in the list.
- A sentence above the bars explains each step in plain English (e.g. *"Two sorted groups are ready to merge: [A, B] and [C, D]"*).
- With the 10 sample applicants the animation has 20 frames.

### Testing and verification

Tests imported the app's functions and compared against `sorted()` (used for validation only, never in the app).

| #  | Test                    | Input                                               | Expected                                     | Result         |
|----|-------------------------|-----------------------------------------------------|----------------------------------------------|----------------|
| 1  | Normal case             | 10 sample applicants                                | Descending by score, matches `sorted()`      | Pass           |
| 2  | Empty list              | `[]`                                                | `[]`, no crash                               | Pass           |
| 3  | Single item             | 1 applicant                                         | Same applicant returned                      | Pass           |
| 4  | Ascending input         | Scores 0 to 7                                       | Reversed to 7 down to 0                      | Pass           |
| 5  | All tied                | 4 applicants, all 0.5 (A, B, C, D)                  | Order unchanged (stable)                     | Pass           |
| 6  | Random stress test      | 500 random lists, 0 to 30 items, duplicates allowed | Matches `sorted(..., reverse=True)`          | Pass (500/500) |
| 7  | Constant feature column | Same GPA for everyone                               | No divide-by-zero; feature contributes 0     | Pass           |
| 8  | Top N blank             | `None`                                              | Treated as 1                                 | Pass           |
| 9  | Top N 0 or negative     | `0`, `-5`                                           | Clamped to 1                                 | Pass           |
| 10 | Top N too large         | `99`                                                | Clamped to 10                                | Pass           |
| 11 | Top N decimal           | `2.7`                                               | Truncated to 2                               | Pass           |
| 12 | Animation length        | 10 applicants                                       | 1 start + 9 merges x 2 frames + 1 final = 20 | Pass           |

Sample-data ranking produced by the app:

| Rank | Applicant | Score |
|------|-----------|-------|
| 1    | Welly     | 0.798 |
| 2    | Bagel     | 0.795 |
| 3    | PP        | 0.785 |
| 4    | RowRow    | 0.738 |
| 5    | Jack      | 0.646 |
| 6    | TiTi      | 0.628 |
| 7    | Chary     | 0.579 |
| 8    | Lee       | 0.498 |
| 9    | CoCo      | 0.360 |
| 10   | Noah      | 0.000 |

## Problem Breakdown & Computational Thinking

**Problem:** Given applicants (`name`, `GPA`, `volunteer_hours`, `essay_score`), compute a final score, sort by it, and display the top N plus the full ranking with an easy-to-follow animation.

### Final score
The features are on different scales (GPA about 2 to 4, hours up to 300, essay 0 to 10), so:
1. **Min-max normalize** each column to 0 to 1: `(value - min) / (max - min)`.
2. **Weighted sum** with weights GPA 0.4, volunteer hours 0.3, essay 0.2, divided by their sum (0.9) so the score stays between 0 and 1.

Rationale: GPA is the strongest evidence of academic ability, volunteering shows commitment, and the essay is subjective so it is weighted lowest. If a column is constant (max = min) the span is set to 1 to avoid dividing by zero. Scores are relative to the current group of applicants.

### Why merge sort
- **Sorts records by a key.** Each applicant is a record with a score, which merge sort handles naturally.
- **Stable.** Tied scores keep their original order (the merge uses `>=`, so the left item goes first), giving predictable tie handling.
- **Guaranteed O(n log n)** whatever the input order.
- **Easy to visualize.** "Split, then merge two sorted groups" maps directly onto animation frames. Quick Sort's pivot partitioning is harder for a beginner to follow.

### Preconditions and assumptions
- **Input does not need to be pre-sorted** (tested on ascending, descending and random input).
- **Every item needs a numeric, non-missing score.** The dataset is built into the app and the app computes the scores itself, so every record always has a valid float score.
- **Both halves must be sorted before merging.** The recursion guarantees this: the left and right halves always finish sorting before `merge` is called.
- **Top N must be valid.** It is clamped to 1 up to the number of applicants (blank, 0 and negative become 1; decimals are truncated).
- **Sorting is implemented by hand.** No `sorted()`, `list.sort()` or library sorting is used in the app.

### Four pillars of computational thinking

- **Decomposition**
  - Prepare data, then compute scores (normalize, then weight).
  - Sort with merge sort: split until each part has 1 item, merge pairs of sorted groups, repeat until one sorted list remains.
  - Display: render each step, then the top N and full ranking.
- **Pattern recognition**
  - The same pattern repeats at every level: split in two, sort each half, merge.
  - Every merge repeats one comparison: compare the front item of each group, take the higher score, advance. Items are copied into order rather than swapped.
- **Abstraction**
  - *Shown:* names, positions, score bars, the two groups being merged (blue and purple), the merge result in plain English, and the final top N in green.
  - *Hidden:* index arithmetic (`lo`, `mid`, `hi`, `i`, `j`), the recursion stack, the normalisation maths, and individual item-by-item comparisons (one frame per merge is enough to follow).
- **Algorithm design**
  - *Data structures:* a pandas `DataFrame` for input, a NumPy array of weights, a list of dictionaries during sorting, and `top_n` (int) and `delay` (float) as user inputs.
  - *Flow:* input (Top N, speed) → processing (score, merge sort) → output (animation, Top N table, Full Ranking table). `run()` is a generator that yields one HTML frame per step, so Gradio updates the page live.

### Flowchart

```mermaid
flowchart TD
    A([User opens app]) --> B[Unsorted applicant table shown]
    B --> C[User sets Top N and seconds per step]
    C --> D[User clicks Sort applicants]
    D --> E[Validate Top N: clamp to 1 .. number of applicants]
    E --> F[Normalise features 0 to 1 and compute weighted score]
    F --> G{List has more than 1 item?}
    G -- No --> L
    G -- Yes --> H[Split list into left and right halves]
    H --> I[Recursively sort left half, then right half]
    I --> J[Frame: left group blue, right group purple]
    J --> K[Merge: repeatedly take the higher front score<br/>Frame: show merged result]
    K --> L{Whole list sorted?}
    L -- No --> G
    L -- Yes --> M[Frame: top N highlighted green]
    M --> N[Show Top N table and Full Ranking table]
    N --> O([End])
```

### Code overview (`app.py`)

| Function                    | Purpose                                                                 |
|-----------------------------|-------------------------------------------------------------------------|
| `score()`                   | Min-max normalises features and computes the weighted score             |
| `merge()`                   | Merges two sorted lists, highest score first (hand-written, stable)     |
| `merge_sort_steps()`        | Recursive merge sort as a generator that yields a snapshot at each step |
| `render()` / `html_table()` | Build the HTML bars and read-only tables                                |
| `run()`                     | Called by Gradio on click; drives the animation and final output        |

## Steps to Run

1. Install Python 3.9 or newer.
2. Install the dependencies:
   ```bash
   pip install gradio numpy pandas
   ```
3. Run the app:
   ```bash
   python app.py
   ```
4. Open the local URL printed in the terminal (usually http://127.0.0.1:7860).
5. Set **Show top N** and **Seconds per step**, then click **Sort applicants**.

## Hugging Face Link

[Add your Hugging Face Space link here](https://huggingface.co/spaces/YOUR-USERNAME/YOUR-SPACE-NAME)

## Author & AI Acknowledgment

**Author:** YOUR NAME (student ID)

**AI acknowledgment:** *(edit this to describe exactly what you did and what AI did)* Claude (Anthropic) was used to help write this README, including the flowchart and test tables, and to run the test cases whose results are reported above. The app code in `app.py` and the merge sort implementation were written by the author.
