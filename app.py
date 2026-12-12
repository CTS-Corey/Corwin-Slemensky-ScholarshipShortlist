import os
import time
import gradio as gr
import numpy as np
import pandas as pd

BLUE = "#3b82f6"
PURPLE = "#a855f7"
GREEN = "#10b981"
GREY = "#9ca3af"

WEIGHT = np.array([0.4, 0.3, 0.2])
WEIGHT = WEIGHT / WEIGHT.sum()
FEATURES = ["GPA", "volunteer_hours", "essay_score"]
SAMPLE_DATA = pd.DataFrame(
    [
        ["RowRow", 3.9, 120, 8.5],
        ["PP", 3.4, 300, 7.0],
        ["Jack", 3.7, 60, 9.2],
        ["CoCo", 3.1, 40, 6.5],
        ["Bagel", 3.8, 200, 8.0],
        ["TiTi", 3.5, 90, 9.0],
        ["Lee", 2.9, 150, 7.5],
        ["Chary", 3.6, 40, 8.8],
        ["Noah", 2.0, 40, 4.2],
        ["Welly", 3.6, 280, 6.8],
    ],
    columns=["name"] + FEATURES,
)

# Create matrix with calculated scores
def score(data, features, weight):
    scored = None # instantiate scored
    X = data[features].to_numpy(dtype=float) # turn only numerical values in data to a numpy matrix
    span = X.max(axis=0) - X.min(axis=0)
    span = np.where(span == 0, 1.0, span)
    X_norm = (X - X.min(axis=0)) / span # convert each value in the matrix to a value from 0 to 1
    scored = data.copy() # copy the converted array
    scored["score"] = X_norm @ weight # multiply matrix by weight vector
    return scored # return matrix with scores

# takes the group of names and returns them as 1 string
def names(group):
    return ", ".join(r["name"] for r in group)

# Merge 2 sorted lists
def merge(left, right, key):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        # ">=" gives descending order; on ties the left item goes first (stable)
        if key(left[i]) >= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])                    # one side is empty; append the rest
    result.extend(right[j:])
    return result

# Merge sort implementation with yields that allow visualisation using Gradio
def merge_sort_steps(items, key):
    arr = list(items)
    yield list(arr), {}, "Starting order, split and merge"

    def sort(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        yield from sort(lo, mid)
        yield from sort(mid, hi)

        left, right = arr[lo:mid], arr[mid:hi]
        colours = {k: BLUE for k in range(lo, mid)}
        colours.update({k: PURPLE for k in range(mid, hi)})
        yield(
            list(arr),
            colours,
            f"Two sorted groups are ready to merge: <b style='color:{BLUE}'>[{names(left)}]</b> "
            f"and <b style='color:{PURPLE}'>[{names(right)}]</b>.",
        )

        arr[lo:hi] = merge(left, right, key)
        yield(
            list(arr),
            {},
            f"Merged by repeatedly taking the higher score from the front of each group "
            f"→ <b>[{names(arr[lo:hi])}]</b>.",
        )

    yield from sort(0, len(arr))
    yield list(arr), {}, "Finished sorting"

# Turns one animation frame into a block of HTML that Gradio displays
def render(records, colours, message):
    rows = []
    for pos, r in enumerate(records):
        colour = colours.get(pos, GREY)
        width = max(r["score"] * 100, 2)
        rows.append(
            f"""
            <div style="display:flex;align-items:center;margin:4px 0">
              <div style="width:28px;text-align:right;margin-right:8px;opacity:.6">{pos + 1}</div>
              <div style="width:90px;font-weight:600">{r['name']}</div>
              <div style="flex:1;background:rgba(128,128,128,.15);border-radius:6px">
                <div style="width:{width:.1f}%;background:{colour};color:white;padding:3px 8px;
                            border-radius:6px;font-size:13px;white-space:nowrap">{r['score']:.3f}</div>
              </div>
            </div>"""
        )
    return f"<div style='font-size:15px;margin-bottom:10px;min-height:44px'>{message}</div>" + "".join(rows)

# Create a table using HTML that does not allow editing
def html_table(df):
    head = "".join(
        f"<th style='text-align:left;padding:6px 12px;border-bottom:2px solid rgba(128,128,128,.4)'>{c}</th>"
        for c in df.columns
    )
    body = "".join(
        "<tr>" + "".join(
            f"<td style='padding:6px 12px;border-bottom:1px solid rgba(128,128,128,.2)'>{v}</td>"
            for v in row
        ) + "</tr>"
        for row in df.itertuples(index=False)
    )
    return f"<table style='border-collapse:collapse;width:100%'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"

# Function Gradio calls when button is clicked
def run(top_n, delay):
    records = score(SAMPLE_DATA, FEATURES, WEIGHT).to_dict("records")
    n = int(min(max(top_n or 1, 1), len(records)))

    final = records
    for snapshot, colours, message in merge_sort_steps(records, key=lambda r: r["score"]):
        yield render(snapshot, colours, message), gr.update(), gr.update()
        time.sleep(delay)

    ranked = pd.DataFrame(final)
    ranked.insert(0, "rank", range(1, len(ranked) + 1))
    ranked["score"] = ranked["score"].round(3)
    yield(
        render(final, {k: GREEN for k in range(n)},
               f"Done! The <b style='color:{GREEN}'>top {n}</b> are highlighted in green."),
        html_table(ranked.head(n)),
        html_table(ranked),
    )

# Gradio layout of the page
with gr.Blocks(title="Scholarship Applicant Ranker") as demo:
    gr.Markdown(
        "# Applicant Ranker\n"
        "Each applicant gets a score from their GPA, volunteer hours and essay score. "
        "Then they are sorted from highest to lowest with **merge sort**."
    )

    with gr.Row():
        top_n = gr.Number(value=3, precision=0, minimum=1, label="Show top N")
        delay = gr.Slider(0.2, 3.0, value=1.2, step=0.1, label="Seconds per step")
        go = gr.Button("Sort applicants", variant="primary")

    gr.Markdown("### Unsorted Data")
    gr.HTML(value=html_table(SAMPLE_DATA))
    gr.Markdown("### Sorting Animation")
    anim = gr.HTML()
    gr.Markdown("### Top N")
    top_out = gr.HTML()
    gr.Markdown("### Full Ranking")
    full_out = gr.HTML()

    go.click(
        fn = run,
        inputs = [top_n, delay],
        outputs = [anim, top_out, full_out]
    )

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860))
    )
