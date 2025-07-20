# filepath: /home/diego/Dropbox/DropboxGit/VizApp/src/modelvizsimple/dataframe_display.py
import pandas as pd
import streamlit as st

from .data_utils import get_dataframe_from_json_entrypoint


def display_dataframes(
    loaded_json_data,
    selected_params,
    config_labels,
    data_retrieval_config,
    add_third_subplot,
):
    with st.expander(config_labels["headers"]["dataframes"]):
        selected_targets = selected_params.get("targets", [])
        if not selected_targets:
            st.write("No targets selected to display data for.")
            return

        for t in selected_targets:
            st.subheader(f"Target: {t}")

            t_df = get_dataframe_from_json_entrypoint(
                loaded_json_data, "df", selected_params, t, data_retrieval_config
            )
            if t_df is None:
                t_df = pd.DataFrame()

            st.write("Data:")
            st.dataframe(t_df)

            if not t_df.empty:
                csv_df = t_df.to_csv(index=False)
                st.download_button(
                    label=f"Download Data as CSV - {t}",
                    data=csv_df,
                    file_name=f"data_{t}.csv",
                    mime="text/csv",
                    key=f"download_data_{t}",
                )
