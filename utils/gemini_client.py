from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_content(prompt_text):
    """
    Generates content using Google GenAI SDK (v1.0+).
    
    Args:
        prompt_text (str): The prompt to send to Gemini.
        
    Returns:
        str: Generated text response.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables. Please check your .env file.")
    
    try:
        client = genai.Client(api_key=api_key)
        # Use gemini-2.5-flash from available models
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt_text
        )
        # Try to extract text from response
        if hasattr(response, 'text') and response.text:
            return response.text
        elif hasattr(response, 'candidates') and response.candidates:
            return response.candidates[0].content.parts[0].text
        else:
            return str(response)
    except Exception as e:
        import traceback
        error_msg = str(e)
        if "getaddrinfo failed" in error_msg or "ConnectError" in error_msg:
             raise Exception(
                 "⚠️ Network Connection Error: Unable to reach Google services.\n"
                 "Please check your internet connection and try again.\n"
                 "If you have a VPN or Proxy enabled, try disabling it."
             )
        raise Exception(f"Gemini API Error: {error_msg}")
