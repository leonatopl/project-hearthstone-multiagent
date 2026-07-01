"""
Subagent B: Personalized Communications Writer
Generates warm, sophisticated, professional email updates/reminders
tailored to each alumnus's location, industry, and special notes.
Uses google-genai package if GEMINI_API_KEY is available; otherwise falls back
to a professional template generator (Dry-Run Mode).
"""

import os
from typing import Dict
from google import genai
from google.genai import types

def get_genai_client():
    """
    Attempts to initialize the Gemini client.
    First checks environment variables, then looks for dotenv.
    """
    # Try importing dotenv just in case they have a .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        return genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Warning: Failed to initialize genai.Client with key: {e}")
        return None

def generate_templated_email(alumnus: Dict[str, str]) -> str:
    """
    Provides a high-quality fallback template representing the required tone and tailored content.
    """
    name = alumnus["Name"]
    loc = alumnus["Location"]
    ind = alumnus["Industry"]
    notes = alumnus["Special_Notes"]

    greeting = f"Dear {name},"
    
    # Customize based on industry or special notes
    body = ""
    if "AI" in notes or "AI" in ind:
        body = (
            f"As we prepare for the upcoming Hearthstone Alumni Gathering in {loc}, "
            f"we are particularly excited about the sessions discussing the intersection of AI agents and the {ind} landscape. "
            f"Given your active interest in AI agents, we would love to schedule a dedicated segment "
            f"for you to share your insights."
        )
    elif "guest" in notes.lower():
        body = (
            f"We are delighted to hear you will be joining us for the Hearthstone Alumni Gathering in {loc}! "
            f"We have noted that you will be bringing a guest, and we are preparing the necessary arrangements "
            f"for both of you to enjoy a wonderful evening of high-level networking and discussions in the field of {ind}."
        )
    elif "time zone" in notes.lower() or "confirm" in notes.lower():
        body = (
            f"We are finalizing the schedule for the Hearthstone Alumni Gathering in {loc}. "
            f"As we coordinate across time zones, we want to confirm the session timings work best for you. "
            f"Your perspective from the {ind} sector will be incredibly valuable to the group."
        )
    else:
        body = (
            f"It is our pleasure to invite you to the Hearthstone Alumni Gathering in {loc}. "
            f"We are bringing together leaders across key industries, and we believe your background in {ind} "
            f"will add tremendous value to our executive roundtable discussions."
        )

    closing = (
        "We look forward to reconnecting and fostering meaningful collaborations.\n\n"
        "Warm regards,\n"
        "Hearthstone Executive Committee"
    )

    return f"{greeting}\n\n{body}\n\n{closing}"

def draft_email_for_alumnus(alumnus: Dict[str, str], prompt_instruction: str = "") -> str:
    """
    Drafts a personalized email for the given alumnus.
    """
    client = get_genai_client()
    if not client:
        # Fallback to dry-run template mode
        return generate_templated_email(alumnus)

    # Use Gemini API to generate the email
    name = alumnus["Name"]
    loc = alumnus["Location"]
    ind = alumnus["Industry"]
    notes = alumnus["Special_Notes"]

    # Construct the instruction and data context
    system_instruction = (
        "You are a professional, high-end email writer for executive events. "
        "Draft a warm, sophisticated, professional email invitation update or reminder tailored to the alumnus. "
        "Keep the tone elite, professional, and conversational. Do not include markdown formatting or metadata placeholders "
        "outside the final email text. Start with the greeting and end with 'Warm regards, Hearthstone Executive Committee'."
    )
    
    user_prompt = f"""
    Alumnus Information:
    Name: {name}
    Location: {loc}
    Industry: {ind}
    Special Notes: {notes}
    
    Instructions:
    {prompt_instruction or 'Draft a warm update/reminder email tailored to their industry and notes.'}
    """

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7
            )
        )
        return response.text.strip()
    except Exception as e:
        print(f"LLM generation failed for {name}: {e}. Falling back to template.")
        return generate_templated_email(alumnus)

if __name__ == "__main__":
    # Quick standalone test
    test_alumnus = {
        "Name": "Alex Vance",
        "Location": "Dallas-Plano",
        "Industry": "Technology",
        "Special_Notes": "Wants to discuss AI agents"
    }
    print("--- Draft (LLM or Template Fallback) ---")
    print(draft_email_for_alumnus(test_alumnus))
