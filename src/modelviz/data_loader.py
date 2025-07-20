# filepath: /home/diego/Dropbox/DropboxGit/VizApp/src/modelviz/data_loader.py
import json
from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image


@st.cache_data(show_spinner=False)
def load_data_dict(filename):
    """
    Loads data from a JSON file, converting JSON strings back to DataFrames.
    Returns the entire loaded and processed JSON structure.
    """

    file_path = Path(filename)
    if not file_path.is_file():
        st.error(f"Data file not found at path: {filename}")
        return None  # Return None on error

    with open(filename, "r") as f:
        loaded_json_data = json.load(f)

    # Process DataFrames within the structure based on new locations
    # Process analysis_tables (entries are direct DataFrame JSON strings)
    if "analysis_tables" in loaded_json_data:
        analysis_tables_dict = loaded_json_data["analysis_tables"]
        for key, entry in analysis_tables_dict.items():
            if isinstance(entry, str):
                # Entry is directly a DataFrame JSON string using 'records' orientation
                try:
                    analysis_tables_dict[key] = pd.read_json(StringIO(entry), orient="records")
                except (ValueError, pd.errors.ParserError) as e:
                    st.warning(f"Failed to parse DataFrame for key {key}: {e}")

    # Process histogram_tables (entries are direct DataFrame JSON strings)
    if "histogram_tables" in loaded_json_data:
        histogram_tables_dict = loaded_json_data["histogram_tables"]
        for key, entry in histogram_tables_dict.items():
            if isinstance(entry, str):
                # Entry is directly a DataFrame JSON string using 'records' orientation
                try:
                    histogram_tables_dict[key] = pd.read_json(StringIO(entry), orient="records")
                except (ValueError, pd.errors.ParserError) as e:
                    st.warning(f"Failed to parse DataFrame for key {key}: {e}")

    # Process global_agg_tables if they contain DataFrames
    if "global_agg_tables" in loaded_json_data:
        global_agg_dict = loaded_json_data["global_agg_tables"]
        for key, value in global_agg_dict.items():
            if isinstance(value, str) and (value.startswith("[") or value.startswith("{")):
                try:
                    # Try to convert string to DataFrame using 'records' orientation
                    global_agg_dict[key] = pd.read_json(StringIO(value), orient="records")
                except (ValueError, pd.errors.ParserError):
                    try:
                        # Fallback to 'split' orientation for backward compatibility
                        global_agg_dict[key] = pd.read_json(StringIO(value), orient="split")
                    except (ValueError, pd.errors.ParserError):
                        # If both fail, keep the original value
                        pass

    # Also handle the old structure for backward compatibility
    if "plot_data" in loaded_json_data:
        plot_data_dict = loaded_json_data["plot_data"]
        for _key, entry in plot_data_dict.items():
            if isinstance(entry, dict):
                if "df" in entry and isinstance(entry["df"], str):
                    entry["df"] = pd.read_json(StringIO(entry["df"]), orient="split")
                if "dfh" in entry and isinstance(entry["dfh"], str):
                    entry["dfh"] = pd.read_json(StringIO(entry["dfh"]), orient="split")
                if "dfhg" in entry and isinstance(entry["dfhg"], str):
                    entry["dfhg"] = pd.read_json(StringIO(entry["dfhg"]), orient="split")

    return loaded_json_data


def load_logo(image_path):
    """
    Loads the logo image.
    """
    try:
        logo = Image.open(image_path)
        return logo
    except FileNotFoundError:
        st.warning(f"Logo file not found at path: {image_path}")
        return None
