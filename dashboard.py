import streamlit as st
from material_tool import load_material_tree, search_material_knowledgebase
import json

# --- 1. Load the Knowledge Base ---
# We load the tree once at the start.
# 'st.cache_data' is a Streamlit feature to speed things up
@st.cache_data
def get_kb():
    """Loads the material_tree.json file."""
    # We call our existing function from material_tool.py
    return load_material_tree()

# --- 2. The Recursive Function for the Collapsible Tree ---
def render_tree(nodes_list):
    """
    This function recursively builds the collapsible sidebar.
    'st.expander' is the Streamlit widget for a collapsible section.
    """
    for node in nodes_list:
        if node['children']:
            # If the node has children, create a collapsible section
            with st.expander(node['name']):
                # --- This is the recursion ---
                # We call the same function on its children
                render_tree(node['children'])
        else:
            # If it's a "leaf node" (no children), just show it as text
            st.text(f"- {node['name']}")

# --- 3. The Main App ---
def run_app():
    # Set the page title and a nice emoji
    st.set_page_config(page_title="Material Dashboard", layout="wide", page_icon="🏗️")
    
    st.title("🏗️ FHNW MAKEathon Material Dashboard")
    st.markdown("An interactive dashboard to explore the `Materialmatrix` Knowledge Base.")

    # Load the data
    material_tree = get_kb()
    if material_tree is None:
        st.error("FATAL: material_tree.json could not be loaded. Make sure it's in the same folder.")
        return

    # --- 4. Define the Layout (Sidebar and Main Page) ---
    
    # --- Sidebar ---
    with st.sidebar:
        st.header("Material Explorer")
        st.markdown("Browse the full hierarchy:")
        # This one call builds the entire collapsible tree
        render_tree(material_tree)

    # --- Main Content Area ---
    st.header("Search the Knowledge Base")
    st.markdown("This uses the *exact same tool* as our AI Agent.")

    # Create a text input box for searching
    search_query = st.text_input("Enter a material name to search:", "Walzasphalt")

    if st.button("Search"):
        if search_query:
            # Call our existing tool function
            result_json_string = search_material_knowledgebase(search_query)
            # Convert the JSON string into a Python dictionary
            result_data = json.loads(result_json_string)

            # --- Display the results ---
            st.subheader(f"Results for: '{result_data['material']}'")
            
            if result_data['status'] == 'found':
                st.success("Material found in Knowledge Base!")
                
                if result_data['subcategories']:
                    st.markdown("**Sub-categories:**")
                    # Display sub-categories as a nice list
                    for cat in result_data['subcategories']:
                        st.markdown(f"- {cat}")
                else:
                    st.info("This material is a 'leaf node' and has no sub-categories.")
            
            elif result_data['status'] == 'not_found':
                st.error("Material not found in Knowledge Base.")
            
            # Show the "raw" JSON data so you can see what the AI sees
            st.divider()
            st.markdown("Raw JSON response (this is what the AI agent sees):")
            st.json(result_data)
        
        else:
            st.warning("Please enter a material name to search.")

if __name__ == "__main__":
    run_app()