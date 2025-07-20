import plotly.express as px

config_labels = {
    "menus": {
        "file": "Select Data File",
        "database": "Select Database",
        "analysis_type": "Select Analysis Type",
        "column_to_analyse": "Select Column to Analyse",
        "target": "Select Target(s)",
    },
    "plot": {
        "x_label": "X-Axis",
        "y_label_line": "Relative Level",
        "title_line": "Simplified Data Visualization",
        "fig_size": (1200, 600),
    },
    "headers": {"main": "📊 Simplified Visualization", "dataframes": "View Underlying Data"},
    "download_buttons": {"df_csv": "Download Data as CSV"},
    "help": {
        "database": "Choose the database to analyze.",
        "analysis_type": "Select the type of analysis to perform.",
        "column_to_analyse": "Pick the column for analysis.",
        "target": "Select the target variable(s) for analysis.",
    },
    "labels": {},
}

config_colors = {
    "line_all": "#1f77b4",  # Default Blue
    "bar_plot": "#ff7f0e",  # Default Orange
    "background": "#FFFFFF",  # White
    "plotly_palette": px.colors.qualitative.Plotly,
    "brick_border_width": 2,
}

analysis_explanations = {
    "analysis_type_1": "This is the analysis i",
    "analysis_type_2": "This is the analysis ii",
    # Add more as needed
}

global_settings = {
    "dictionary_aggregated_values": {"mean": 100, "median": 1000}
    # Add other global settings here if needed
}

custom_xticks = {
    #    'column1': {
    #        'xticks': [0, 5, 10, 15],
    #        'xticklabels': ['A', 'B', 'C', 'D']
    #    }
    "column1": {"xticks": list(range(1, 101)), "xticklabels": [str(i) for i in range(1, 101)]}
    # Add more entries if needed
}

data_retrieval_config = {
    "df": {
        "source_dict_key": "analysis_tables",
        "data_field_in_entry": None,
        "key_params": ["agg", "analysis", "column", "db", "group", "target"],
        "fixed_params": {"agg": "mean", "group": "None"},
        "key_generator_type": "full",
    },
    "global_data": {
        "source_dict_key": "global_agg_tables",
        "data_field_in_entry": None,
        "key_params": [],
        "fixed_params": {},
        "key_generator_type": "none",
    },
}
