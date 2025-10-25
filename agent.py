import json
import vertexai  # The main package

# Import high-level classes from 'vertexai'
from vertexai.generative_models import (
    GenerativeModel,
    Tool,
    Part,
    FunctionDeclaration
)

# --- THIS IS THE FIX ---
# We no longer need to import Schema or Type.
# We will use a plain Python dictionary instead.
# -----------------------

from material_tool import search_material_knowledgebase # <-- Our tool is the same

# --- 1. CONFIGURE YOUR PROJECT ---
PROJECT_ID = "fhnw-makeathon25zrh-605"  # e.g., "fhnw-makeathon-2025"
LOCATION = "us-central1"     # e.g., "us-central1"

# --- 2. DEFINE THE TOOL ---

# --- THIS IS THE NEW, CORRECTED SCHEMA ---
# It's a plain Python dictionary, not a Schema object.
# This dictionary follows the OpenAPI 3.0 standard.
search_tool_parameters_dict = {
    "type": "OBJECT", # Use simple strings
    "properties": {
        "material_name": {
            "type": "STRING", # Use simple strings
            "description": "The name of the material to search for, e.g., 'Walzasphalt' or 'Holz'."
        }
    },
    "required": ["material_name"]
}
# ----------------------------------------

search_tool_declaration = FunctionDeclaration(
    name="search_material_knowledgebase",
    description=(
        "Searches the FHNW MAKEathon material database (Materialmatrix) "
        "to find a specific material and list its sub-categories. "
        "Use this for any question about material types, sub-types, "
        "or what a material is made of."
    ),
    # We pass the new dictionary directly. The library will handle it.
    parameters=search_tool_parameters_dict
)

# This uses the correctly imported 'Tool'
vertex_tool = Tool(
    function_declarations=[search_tool_declaration],
)

# This dictionary maps the tool name (str) to the actual function
tool_dispatch = {
    "search_material_knowledgebase": search_material_knowledgebase
}

# --- 3. INITIALIZE THE AGENT ---
vertexai.init(project=PROJECT_ID, location=LOCATION)

# This uses the correctly imported 'GenerativeModel'
model = GenerativeModel(
    "gemini-2.5-pro",
    tools=[vertex_tool]
)

chat = model.start_chat()

print("--- AI Agent Initialized (Model: Vertex AI Gemini 1.0 Pro) ---")
print("I am an expert on the MAKEathon Materialmatrix.")
print("Type 'exit' to quit.")

# --- 4. START THE CONVERSATION LOOP ---
while True:
    user_prompt = input("\nYou: ")
    if user_prompt.lower() == 'exit':
        break

    response = chat.send_message(user_prompt)
    
    try:
        function_call = response.candidates[0].content.parts[0].function_call
        
        if function_call.name:
            tool_name = function_call.name
            tool_args = function_call.args
            
            print(f"🤖 Agent is thinking... (Decided to use tool: {tool_name})")
            
            if tool_name in tool_dispatch:
                function_to_call = tool_dispatch[tool_name]
                args_dict = {key: value for key, value in tool_args.items()}
                
                tool_response_string = function_to_call(**args_dict)
                
                # This uses the correctly imported 'Part'
                final_response = chat.send_message(
                    Part.from_function_response(
                        name=tool_name,
                        response={
                            "content": tool_response_string, 
                        }
                    )
                )
                
                print(f"AI: {final_response.candidates[0].content.parts[0].text}")
                
            else:
                print(f"Error: Model tried to call unknown tool: {tool_name}")

    except (AttributeError, IndexError):
        try:
            print(f"AI: {response.candidates[0].content.parts[0].text}")
        except Exception as e:
            print(f"An error occurred. Response: {e}")