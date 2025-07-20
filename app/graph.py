import random
import string

import networkx as nx
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

# Set Streamlit page configuration
st.set_page_config(layout="wide", page_title="Interactive Graph Visualization")

st.title("Interactive Directed Graph Visualization")


# --- Graph Generation ---
@st.cache_data
def generate_random_graph(num_nodes=200, num_edges=120):
    """Generates a random directed graph with specified number of nodes and edges."""
    G = nx.DiGraph()
    # Generate more readable node names
    node_names = ["".join(random.choices(string.ascii_uppercase + string.digits, k=5)) for _ in range(num_nodes)]
    G.add_nodes_from(node_names)

    # Add random edges
    for _ in range(num_edges):
        source, target = random.sample(node_names, 2)
        if not G.has_edge(source, target):
            G.add_edge(source, target, weight=round(random.uniform(0.1, 5.0), 2))
    return G


# --- State Management ---
if "graph" not in st.session_state:
    st.session_state.graph = generate_random_graph()

G = st.session_state.graph
node_list = sorted(list(G.nodes()))

# --- Sidebar Controls ---
st.sidebar.header("Controls")

if st.sidebar.button("Generate New Random Graph"):
    st.session_state.graph = generate_random_graph()
    # To be safe, clear search and selection when graph changes
    st.session_state.selected_node = None
    st.session_state.search_query = ""
    st.rerun()

st.sidebar.markdown("---")

# Node Search
search_query = st.sidebar.text_input("Search for a node:", key="search_query")
if search_query:
    filtered_nodes = [node for node in node_list if search_query.lower() in node.lower()]
else:
    filtered_nodes = node_list

# Node Selection
selected_node = st.sidebar.selectbox(
    "Select a node to highlight neighbors:",
    [""] + filtered_nodes,
    key="selected_node",
    index=0,  # Default to no selection
    help="Choose a node to see its incoming and outgoing connections.",
)


# --- Graph Visualization ---
def create_interactive_graph(graph, selected_node):
    """Creates a pyvis interactive graph visualization."""
    # Using cdn_resources='in_line' bundles all JS and CSS into the HTML file
    net = Network(
        height="750px", width="100%", bgcolor="#222222", font_color="white", directed=True, cdn_resources="in_line"
    )

    # Set physics options for a better layout
    net.set_options("""
    var options = {
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -50,
          "centralGravity": 0.01,
          "springLength": 230,
          "springConstant": 0.08
        },
        "maxVelocity": 50,
        "minVelocity": 0.75,
        "solver": "forceAtlas2Based",
        "timestep": 0.35
      }
    }
    """)

    # Default colors
    default_node_color = "#66a3ff"
    default_edge_color = "#888888"
    selected_color = "#ff4d4d"
    incoming_color = "#33cc33"
    outgoing_color = "#ffaa00"

    # Get neighbors of the selected node
    predecessors = set(graph.predecessors(selected_node)) if selected_node else set()
    successors = set(graph.successors(selected_node)) if selected_node else set()

    # Add nodes and edges to the pyvis network
    for node in graph.nodes():
        node_color = default_node_color
        node_size = 15
        if node == selected_node:
            node_color = selected_color
            node_size = 25
        elif node in predecessors:
            node_color = incoming_color
            node_size = 20
        elif node in successors:
            node_color = outgoing_color
            node_size = 20

        net.add_node(node, label=node, color=node_color, size=node_size)

    for edge in graph.edges(data=True):
        source, target, data = edge
        edge_width = 1
        edge_color = default_edge_color

        # Highlight edges connected to the selected node
        if selected_node:
            if source == selected_node and target in successors:
                edge_color = outgoing_color
                edge_width = 3
            elif target == selected_node and source in predecessors:
                edge_color = incoming_color
                edge_width = 3

        net.add_edge(source, target, width=edge_width, color=edge_color, title=f"Weight: {data.get('weight', 1)}")

    return net


# --- Main App Body ---
st.markdown("### Graph View")
st.write(
    """Interact with the graph by dragging nodes. Use the controls on the left to search and highlight specific nodes "
    and their connections."""
)

# Create the graph visualization
net_viz = create_interactive_graph(G, selected_node)

# Generate and display the graph HTML
try:
    # Save the graph to a temporary HTML file
    file_path = "interactive_graph.html"
    net_viz.save_graph(file_path)

    # Read the content of the file
    with open(file_path, "r", encoding="utf-8") as f:
        html_code = f.read()

    # Display the graph in Streamlit
    components.html(html_code, height=800, scrolling=True)

except Exception as e:
    st.error(f"An error occurred while displaying the graph: {e}")


# --- Instructions and Info ---
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### How to Use")
    st.markdown("""
    - **Pan & Zoom:** Use your mouse wheel to zoom in and out. Click and drag the background to pan across the graph.
    - **Search:** Use the search box in the sidebar to filter the node list.
    - **Highlight:** Select a node from the dropdown to highlight it (red) along with its incoming (green) and outgoing
        (orange) neighbors.
    """)

with col2:
    st.markdown("#### Legend")
    st.markdown(
        f"""
    - <span style='color:{"#ff4d4d"};'>&#9679;</span> **Selected Node**
    - <span style='color:{"#33cc33"};'>&#9679;</span> **Incoming Node** (Predecessor)
    - <span style='color:{"#ffaa00"};'>&#9679;</span> **Outgoing Node** (Successor)
    - <span style='color:{"#66a3ff"};'>&#9679;</span> **Default Node**
    """,
        unsafe_allow_html=True,
    )
