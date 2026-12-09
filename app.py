import gradio as gr
import numpy as np
import pandas as pd

WEIGHT = np.array([0.4, 0.3, 0.2])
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

def score(data, features, weight):
    scored = None # instantiate scored
    X = data[features].to_numpy(dtype=float) # turn only numerical values in data to a numpy matrix
    X_norm = (X - X.min(axis=0)) / (X.max(axis=0) - X.min(axis=0)) # convert each value in the matrix to a value from 0 to 1
    scored = data.copy() # copy the converted array
    scored["score"] = X_norm @ weight # multiply matrix by weight vector
    return scored # return matrix with scores

#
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

def merge_sort(items, key):
    if len(items) <= 1:                        # base case: already sorted
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)        # sort each half...
    right = merge_sort(items[mid:], key)
    return merge(left, right, key)             # ...then merge them

def rank_applicants(data, features, weight):
    scored = score(data, features, weight)
    records = scored.to_dict("records")        # list of {"name":..., "score":...}
    ordered = merge_sort(records, key=lambda r: r["score"])
    ranked = pd.DataFrame(ordered)
    ranked.insert(0, "rank", range(1, len(ranked) + 1))
    return ranked

ranked = rank_applicants(SAMPLE_DATA, FEATURES, WEIGHT)
print(ranked.round(3))          # full ranking
print(ranked.head(3).round(3))  # top N
