import pandas as pd
import streamlit as st

from .keygen import key_generator


def get_dataframe_from_json_entrypoint(
    loaded_json_data, data_type, current_selection_params, target_override, data_retrieval_config
):
    """
    Retrieves a specific DataFrame (df, dfh, dfhg) based on configuration.

    Args:
        loaded_json_data (dict): The fully loaded JSON data.
        data_type (str): Type of data to retrieve ('df', 'dfh', 'dfhg', 'global_data').
        current_selection_params (dict): Current user selections from sidebar.
        target_override (str or None): Specific target for 'df' or 'dfhg', or None.
                                       For 'dfh', target might be ignored or taken from key_params.
        data_retrieval_config (dict): The global data retrieval configuration.

    Returns:
        pd.DataFrame or None: The requested DataFrame or None if not found.
    """
    if data_type not in data_retrieval_config:
        st.error(f"Configuration for data type '{data_type}' not found.")
        return pd.DataFrame()  # Return empty DataFrame

    config_for_type = data_retrieval_config[data_type]
    source_dict_name = config_for_type["source_dict_key"]
    data_field_name = config_for_type["data_field_in_entry"]
    key_param_names = config_for_type["key_params"]
    fixed_params = config_for_type.get("fixed_params", {})
    key_generator_type = config_for_type.get("key_generator_type", "full")

    # Handle global data differently (no key generation needed)
    if key_generator_type == "none":
        if source_dict_name not in loaded_json_data:
            st.error(f"Source dictionary '{source_dict_name}' not found in loaded data.")
            return pd.DataFrame()
        return loaded_json_data[source_dict_name]

    # Build the parameters for key generation based on the key generator type
    if key_generator_type == "full":
        # Full key generation: key = key_generator(key_params, preserve_types=True)
        key_gen_params = {p: current_selection_params[p] for p in key_param_names if p in current_selection_params}
        # Apply fixed parameters
        key_gen_params.update(fixed_params)
        # Override target if provided
        if target_override is not None and "target" in key_param_names:
            key_gen_params["target"] = target_override

        data_key = key_generator(key_gen_params, preserve_types=True)

    elif key_generator_type == "simple":
        # Simple key generation based on specific patterns
        if data_type == "dfh":
            # key_dfh = key_generator({'column': task['column'], 'group': "None"}, preserve_types=True)
            key_gen_params = {"column": current_selection_params.get("column")}
            key_gen_params.update(fixed_params)  # This will add 'group': "None"
            data_key = key_generator(key_gen_params, preserve_types=True)

        elif data_type == "dfhg":
            # key_dfhg = key_generator({'column': task['column'], 'group': str(task['group'])}, preserve_types=True)
            key_gen_params = {
                "column": current_selection_params.get("column"),
                "group": str(current_selection_params.get("group", "")),
            }
            key_gen_params.update(fixed_params)
            data_key = key_generator(key_gen_params, preserve_types=True)

        else:
            st.error(f"Simple key generation not defined for data type '{data_type}'.")
            return pd.DataFrame()

    else:
        st.error(f"Unknown key generator type '{key_generator_type}' for data type '{data_type}'.")
        return pd.DataFrame()

    if source_dict_name not in loaded_json_data:
        st.error(f"Source dictionary '{source_dict_name}' not found in loaded data.")
        return pd.DataFrame()  # Return empty DataFrame

    source_dict = loaded_json_data[source_dict_name]

    if data_key not in source_dict:
        st.warning(
            f"Data key '{data_key}' not found in source dictionary '{source_dict_name}'. "
            f"Available keys: {list(source_dict.keys())[:10]}..."  # Show only first 10 keys
        )
        return pd.DataFrame()  # Return empty DataFrame to avoid downstream errors

    entry = source_dict[data_key]

    # If data_field_name is None, return the entry directly (for global data)
    if data_field_name is None:
        return entry

    if data_field_name not in entry:
        # st.warning(
        # f"Data field '{data_field_name}' not found in entry for key '{data_key}'. Entry keys: {entry.keys()}")
        return pd.DataFrame()  # Return empty DataFrame

    # The data should already be a DataFrame due to processing in load_data_dict
    return entry[data_field_name]
