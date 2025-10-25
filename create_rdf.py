import json
import re
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS

# --- 1. Setup ---

def slugify(name):
    """
    Converts a material name (like 'Asphaltbeläge') into a
    URL-safe ID (like 'Asphaltbelaege').
    """
    name = str(name).strip()
    name = name.replace(' ', '_')
    # Remove special German characters
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue').replace('ß', 'ss')
    # Remove all other non-alphanumeric characters
    name = re.sub(r'[^a-zA-Z0-9_-]', '', name)
    return name

def load_material_tree():
    """Loads the clean JSON file."""
    with open('material_tree.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# --- 2. The Recursive Triple Builder ---

def build_triples(graph, nodes_list, namespace, parent_uri=None):
    """
    Recursively walks the JSON tree and adds triples to the graph.
    """
    # Define our relationship (predicate)
    has_subtype = URIRef(namespace + "hasSubtype")
    
    for node in nodes_list:
        node_name = node['name']
        node_slug = slugify(node_name)
        
        if not node_slug:
            continue # Skip empty nodes

        # Create a unique ID (URI) for this material
        node_uri = URIRef(namespace + node_slug)

        # Add a "label" so it's human-readable in the graph
        graph.add((node_uri, RDFS.label, Literal(node_name)))
        
        # Add its "type"
        graph.add((node_uri, RDF.type, URIRef(namespace + "Material")))

        # If it has a parent, link it
        if parent_uri:
            graph.add((parent_uri, has_subtype, node_uri))
        
        # --- Recursion ---
        # If this node has children, process them
        if node['children']:
            build_triples(graph, node['children'], namespace, parent_uri=node_uri)

# --- 3. Main execution ---

if __name__ == "__main__":
    print("Starting RDF conversion...")
    
    # Define our project's unique namespace
    NS = Namespace("http://makeathon.fhnw.ch/materials#")
    
    # Create a new, empty graph
    g = Graph()
    
    # Bind our prefix to the graph (makes the output file cleaner)
    g.bind("mat", NS)
    g.bind("rdfs", RDFS)

    # Load the JSON data
    tree = load_material_tree()

    # --- Start the recursive process ---
    # We create a virtual "root" node for all top-level categories
    root_uri = URIRef(NS + "MaterialMatrix")
    g.add((root_uri, RDFS.label, Literal("Material Matrix")))
    build_triples(g, tree, NS, parent_uri=root_uri)
    
    # --- Save the graph ---
    output_file = "material_graph.ttl"
    g.serialize(destination=output_file, format="turtle")
    
    print(f"\n--- SUCCESS! ---")
    print(f"Knowledge Graph created and saved to '{output_file}'.")
    print(f"Total triples generated: {len(g)}")