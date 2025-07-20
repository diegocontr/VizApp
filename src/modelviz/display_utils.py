from urllib.parse import parse_qs

import pandas as pd
import streamlit as st


def display_global_agg_tables(global_agg_tables):
    """
    Parses and displays aggregated data tables in a structured format.

    Args:
        global_agg_tables (dict): A dictionary where keys are query strings
                                  and values are pandas DataFrames.
    """
    if not global_agg_tables:
        st.info("No global aggregated tables to display.")
        return

    # The dataframes are stored as dicts after JSON serialization, so we convert them back
    try:
        parsed_dfs = {k: pd.DataFrame(v) for k, v in global_agg_tables.items()}
    except Exception as e:
        st.error(f"Could not parse dataframes from global_agg_tables. Error: {e}")
        st.write("Data received:", global_agg_tables)
        return

    parsed_data = {}
    for key, df in parsed_dfs.items():
        params = parse_qs(key)
        target = params.get("target", [None])[0]
        agg = params.get("agg", [None])[0]
        group = params.get("group", [None])[0]

        if not all([target, agg, group]):
            continue

        if target not in parsed_data:
            parsed_data[target] = {"grouped": {}, "ungrouped": {}}

        if group == "None":
            parsed_data[target]["ungrouped"][agg] = df
        else:
            parsed_data[target]["grouped"][agg] = df

    targets = list(parsed_data.keys())
    if not targets:
        st.warning("No valid aggregated data found after parsing.")
        return

    selected_target = st.selectbox("Select Target Variable", options=targets)

    if selected_target and selected_target in parsed_data:
        target_data = parsed_data[selected_target]

        # Ungrouped data
        st.subheader(f"Overall Aggregations for {selected_target}")
        if target_data["ungrouped"]:
            ungrouped_summary = {
                agg: df.iloc[0, 0] for agg, df in target_data["ungrouped"].items() if not df.empty
            }
            st.table(pd.Series(ungrouped_summary, name="Value"))
        else:
            st.info("No overall aggregations available for this target.")

        # Grouped data
        st.subheader(f"Grouped Aggregations for {selected_target}")
        if target_data["grouped"]:
            # Assuming all grouped dataframes share the same group column.
            # We can merge them together.
            merged_df = None
            group_col_name = None
            for agg, df in target_data["grouped"].items():
                if df.empty:
                    continue
                
                # Find the group column (the one that is not the target)
                if len(df.columns) > 1:
                    current_group_col = [c for c in df.columns if c != selected_target]
                    if current_group_col:
                        group_col_name = current_group_col[0]

                renamed_df = df.rename(columns={selected_target: agg})
                if merged_df is None:
                    merged_df = renamed_df
                else:
                    if group_col_name and group_col_name in renamed_df.columns:
                         merged_df = pd.merge(merged_df, renamed_df, on=group_col_name, how="outer")
                    else: # Fallback for single column dataframes
                        merged_df = pd.concat([merged_df, renamed_df], axis=1)

            if merged_df is not None:
                st.dataframe(merged_df)
            else:
                st.info("No grouped aggregations available for this target.")
        else:
            st.info("No grouped aggregations available for this target.")


def display_metadata(metadata):
    """
    Displays metadata in a stylish format.

    Args:
        metadata (dict): The metadata dictionary.
    """
    if not metadata:
        st.info("No metadata to display.")
        return

    st.subheader("Analysis Metadata")

    col1, col2 = st.columns(2)

    created_at = metadata.get("created_at")
    if created_at:
        try:
            # Attempt to parse and format the date for better display
            from datetime import datetime
            date_obj = datetime.fromisoformat(created_at)
            col1.metric("Creation Date", date_obj.strftime("%Y-%m-%d"), date_obj.strftime("%H:%M:%S"))
        except (ValueError, TypeError, ImportError):
            # Fallback for unexpected date formats or if datetime is not available
            col1.metric("Creation Time", str(created_at))

    notebook = metadata.get("notebook")
    if notebook:
        col2.metric("Notebook", notebook)

    description = metadata.get("description")
    if description:
        st.markdown("---")
        st.subheader("Description")
        st.markdown(f"> {description}")
