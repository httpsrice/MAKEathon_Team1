import vertexai
from vertexai.generative_models import GenerativeModel, Part
from PIL import Image
import io

# --- 1. CONFIGURE YOUR PROJECT ---
# Use the same project and location as your agent.py
PROJECT_ID = "fhnw-makeathon25zrh-605"  # Your project ID
LOCATION = "europe-west4"     # Or "us-central1" if you changed it

# --- 2. FUNCTION TO LOAD THE IMAGE ---
def load_image_bytes(image_file):
    """Loads an image and returns its raw bytes."""
    try:
        with Image.open(image_file) as img:
            # We need to save the image to a temporary 'bytes buffer'
            # to get it in the right format (e.g., PNG)
            byte_arr = io.BytesIO()
            img.save(byte_arr, format='PNG')
            return byte_arr.getvalue()
    except FileNotFoundError:
        print(f"Error: Image file '{image_file}' not found.")
        return None
    except Exception as e:
        print(f"Error loading image: {e}")
        return None

# --- 3. MAIN SCRIPT ---
if __name__ == "__main__":
    
    # The name of the screenshot you just saved
    legend_image_file = "legend.png"
    
    # Load the image data
    image_bytes = load_image_bytes(legend_image_file)
    
    if image_bytes:
        print("--- Image loaded successfully. ---")
        
        # Initialize Vertex AI
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        
        # Load the same model as our agent
        # We are using 2.5 because it's excellent at vision
        model = GenerativeModel("gemini-2.5-pro") 
        
        # This is the "multimodal" part. We create a 'Part' from the image.
        image_part = Part.from_data(
            data=image_bytes,
            mime_type="image/png"
        )

        # This is the prompt. We are "grounding" the AI to the image.
        # It's very specific to the plans.
        prompt = """
        You are an expert architect. Analyze this image of a plan legend.
        1.  Look for the "Projektiert" (Projected) column.
        2.  List *only* the material names you find under this "Projektiert" section.
        3.  Do not include "Bestehend" (Existing) materials.
        4.  Return the list as a simple, clean, comma-separated string.
            Example: Pflästerung, Chaussierung, Betonbelag
        """
        
        print("--- Sending image and prompt to Gemini... ---")
        
        # Send both the text prompt AND the image part
        response = model.generate_content([prompt, image_part])
        
        print("\n--- AI Response ---")
        print(response.text)
        
        print("\n--- Next Step ---")
        print("You can now take this list of materials and test them, one by one,")
        print("in your 'agent.py' or 'dashboard.py' to see if they are in your KB!")