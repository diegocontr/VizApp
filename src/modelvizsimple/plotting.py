# filepath: /home/diego/Dropbox/DropboxGit/VizApp/src/modelvizsimple/plotting.py
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from .data_utils import get_dataframe_from_json_entrypoint


def create_figure(
    loaded_json_data,
    selected_params,
    viz_configs,
):
    config_labels = viz_configs["config_labels"]
    config_colors = viz_configs["config_colors"]
    custom_xticks = viz_configs["custom_xticks"]
    data_retrieval_config = viz_configs["data_retrieval_config"]

    selected_column = selected_params.get("column")
    selected_targets = selected_params.get("targets", [])

    fig_plotly = make_subplots(
        rows=1,
        cols=1,
        subplot_titles=[config_labels["plot"]["title_line"]],
    )

    num_targets = len(selected_targets)
    bar_width = 0.8  # The total width for a group of bars
    bar_padding = 0.1 # Padding between bricks
    brick_width = (bar_width / num_targets) - bar_padding if num_targets > 1 else bar_width

    for i, target in enumerate(selected_targets):
        df = get_dataframe_from_json_entrypoint(
            loaded_json_data,
            "df",
            selected_params,
            target,
            data_retrieval_config,
        )

        if df is None or df.empty:
            st.error(f"No data available for the target: {target}")
            continue

        if "y" not in df.columns or "x" not in df.columns:
            st.error(f"DataFrame for target {target} is missing 'x' or 'y' columns.")
            continue

        df_sorted = df.sort_values(by=["x"])

        x_points = []
        y_points = []
        colors = []

        # Calculate the offset for each target to group the bars
        offset = (i - (num_targets - 1) / 2) * (brick_width + bar_padding)

        for _, row in df_sorted.iterrows():
            x_val, y_val = row["x"], int(row["y"])
            color = "red" if y_val > 0 else "green" if y_val < 0 else "grey"
            
            if y_val > 0:
                for j in range(1, y_val + 1):
                    x_points.append(x_val + offset)
                    y_points.append(j)
                    colors.append(color)
            elif y_val < 0:
                for j in range(-1, y_val - 1, -1):
                    x_points.append(x_val + offset)
                    y_points.append(j)
                    colors.append(color)

        fig_plotly.add_trace(
            go.Bar(
                x=x_points,
                y=[1 if y > 0 else -1 for y in y_points],
                base=[y - 1 if y > 0 else y + 1 for y in y_points],
                width=brick_width,
                name=target,
                marker_color=colors,
                marker_line_width=viz_configs["config_colors"].get("brick_border_width", 1),
                marker_line_color="white",
            ),
            row=1,
            col=1,
        )

    if not fig_plotly.data:
        st.error("No data was plotted. Check your selections.")
        st.stop()

    fig_plotly.update_yaxes(title_text="Relative Level (to mean)", range=[-5.5, 5.5], row=1, col=1)
    fig_plotly.update_xaxes(title_text=config_labels["plot"]["x_label"], row=1, col=1)

    fig_width, fig_height = config_labels["plot"]["fig_size"]
    fig_plotly.update_layout(
        height=fig_height,
        width=fig_width,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor=config_colors["background"],
        paper_bgcolor=config_colors["background"],
        margin=dict(l=50, r=50, t=100, b=50),
        barmode="group",
    )

    for trace in fig_plotly.data:
        if trace.type == "bar":
            trace.hovertemplate = f"Level: %{{base_y}}<extra>{trace.name}</extra>"


    return fig_plotly, False  # No third subplot


def map_xticks(d):
    return dict(zip(d["xticks"], d["xticklabels"]))
