import pandas as pd
import streamlit as st


def calculate_variation_against_target(y_series, y_ref_series):
    """
    Calculates the percentage variation of y_series with respect to y_ref_series.

    Args:
        y_series (pd.Series): The data series for the target.
        y_ref_series (pd.Series): The data series for the reference target.

    Returns:
        pd.Series: A series with the calculated percentage variation.
    """
    # Align series on their index, y_ref_series can have missing values if not present for all x values
    y_series, y_ref_series = y_series.align(y_ref_series, join="left")

    # Handle division by zero
    # Where y_ref_series is 0, variation is undefined. We can return NaN or 0.
    # Let's return 0 and maybe show a warning.
    variation = pd.Series([0.0] * len(y_series), index=y_series.index)
    non_zero_ref = y_ref_series != 0

    # Only calculate for non-zero reference values
    variation[non_zero_ref] = 100 * (y_series[non_zero_ref] - y_ref_series[non_zero_ref]) / y_ref_series[non_zero_ref]

    if y_ref_series.isnull().any():
        st.warning("Reference target has missing values. Variation for those points will be NaN and converted to 0.")
        variation = variation.fillna(0)

    return variation


def get_reference_series(y_series, var_y_type, y0=None, y_ref_series=None):
    """
    Determines the reference series for variation calculation.
    """
    if var_y_type == "min":
        return pd.Series([y_series.min()] * len(y_series), index=y_series.index)
    elif var_y_type == "max":
        return pd.Series([y_series.max()] * len(y_series), index=y_series.index)
    elif var_y_type == "target" and y_ref_series is not None:
        return y_ref_series
    elif y0 is not None:
        return pd.Series([y0] * len(y_series), index=y_series.index)
    return None


def calculate_variation(y_series, var_y_type, y0=None, y_ref_series=None):
    """
    Calculates the percentage variation of a series y_series based on the specified type.
    """
    if y_series.empty:
        return pd.Series([], dtype=float)

    ref_series = get_reference_series(y_series, var_y_type, y0, y_ref_series)

    if ref_series is None:
        if y0 == 0 and var_y_type not in ["min", "max", "target"]:
            st.warning(f"y0 is zero for var_y calculation (type: {var_y_type}). Setting Var Y to 0.")
        return pd.Series([0] * len(y_series), index=y_series.index)

    return calculate_variation_against_target(y_series, ref_series)
