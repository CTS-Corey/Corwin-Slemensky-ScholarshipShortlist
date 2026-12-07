import gradio as gr
import numpy as np
import pandas as pd

def calculate_weight(gpa, volunteer_hours, essay_score):
    weight = np.array([gpa, volunteer_hours, essay_score])
    return weight

FEATURES = ["GPA", "volunteer_hours", "essay_score"]
SAMPLE = pd.DataFrame(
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
    DATA = None
    FEATURES = None
    WEIGHT = None

    DATA = data
    FEATURES = features
    WEIGHT = weight

    X = DATA[FEATURES].to_numpy(dtype=float)
    X_norm = (X - X.min(axis=0)) / (X.max(axis=0) - X.min(axis=0))
    weight = np.array([WEIGHT])
    DATA["score"] = X_norm @ WEIGHT
    #print(DATA.sort_values("score", ascending=False).round(3))
    return data

print(score(SAMPLE, FEATURES, calculate_weight(0.4,0.2,0.4)).sort_values("score", ascending=False).round(3))
