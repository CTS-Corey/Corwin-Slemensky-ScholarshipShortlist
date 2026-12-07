import gradio as gr
import numpy as np
import pandas as pd

def calculate_weight(gpa, volunteer_hours, essay_score):
    weight = np.array([gpa, volunteer_hours, essay_score])
    return weight
