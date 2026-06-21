# groq_client.py
# Groq API client for the Real Estate AI Message Generator.
import os
from groq import Groq
from dotenv import load_dotenv
from prompts import (
    get_system_prompt,
    get_whatsapp_prompt,
    get_sms_prompt,
    get_linkedin_prompt,
    get_email_prompt,
    get_cold_call_prompt,
)
load_dotenv()
MODEL = "llama-3.3-70b-versatile"
def _get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. Please add it to your .env file."
        )
    return Groq(api_key=api_key)
def _call_groq(prompt, max_tokens=1024):
    client = _get_client()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": get_system_prompt()},
            {"role": "user", "content": prompt},
        ],
        max_tokens=max_tokens,
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()
def generate_all_messages(client_name, budget, property_type, location, last_interaction, tone):
    params = dict(
        client_name=client_name,
        budget=budget,
        property_type=property_type,
        location=location,
        last_interaction=last_interaction,
        tone=tone,
    )
    results = {}
    results["whatsapp"] = _call_groq(get_whatsapp_prompt(**params), max_tokens=512)
    results["sms"]      = _call_groq(get_sms_prompt(**params), max_tokens=100)
    results["linkedin"] = _call_groq(get_linkedin_prompt(**params), max_tokens=200)
    results["email"]    = _call_groq(get_email_prompt(**params), max_tokens=800)
    results["cold_call"]= _call_groq(get_cold_call_prompt(**params), max_tokens=1200)
    return results
