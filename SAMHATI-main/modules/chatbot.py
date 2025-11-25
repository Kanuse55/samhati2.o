import pandas as pd

# 1. Safe Import: Prevents crash if 'openai' library is missing
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

ENDPOINT = "https://models.inference.ai.azure.com"
MODEL_NAME = "gpt-4o" 

def _generate_offline_response(recommended_drugs_df):
    """Fallback response when AI is unavailable."""
    if recommended_drugs_df.empty:
        return (
            "👋 **Hello! (Offline Mode)**\n\n"
            "I cannot connect to the AI brain right now, but I can still search the database.\n"
            "Try typing a condition like:\n"
            "- *'I have a headache'*\n"
            "- *'Best medicine for acne'*"
        )

    top_drug = recommended_drugs_df.iloc[0]
    return (
        f"**✅ Database Match (Offline Mode):**\n\n"
        f"Based on your symptoms, I found: **{top_drug['medical_condition']}**.\n\n"
        f"**Top Recommendation:**\n"
        f"💊 **{top_drug['drug_name']}**\n"
        f"⭐ **Rating:** {top_drug['rating']}/10 ({top_drug['no_of_reviews']:.0f} reviews)\n\n"
        f"⚠️ **Side Effects:** {str(top_drug['side_effects'])[:100]}...\n\n"
        f"*(Note: AI features are currently unavailable. Showing database records only.)*"
    )

def get_ai_response(api_key, user_input, recommended_drugs_df, chat_history):
    """
    Smart Switcher:
    - If Token exists + OpenAI installed + Internet OK -> Uses GPT-4o
    - Otherwise -> Uses Offline Database Template
    """
    
    # 1. CHECK PRE-REQUISITES
    # If no library installed OR no valid key provided -> Go Offline
    if not HAS_OPENAI or not api_key or len(api_key) < 10 or "token" in api_key.lower():
        return _generate_offline_response(recommended_drugs_df)

    # 2. PREPARE ONLINE CONTEXT
    client = OpenAI(base_url=ENDPOINT, api_key=api_key)

    system_instruction = """
    You are PharmaConnect, a helpful medical assistant. 
    Use the provided CONTEXT regarding drugs to answer the user.
    If the context is empty, give general medical advice but advise seeing a doctor.
    """

    context_text = ""
    if not recommended_drugs_df.empty:
        top_drugs = recommended_drugs_df.head(3)
        drugs_str = "\n".join([f"- {row['drug_name']} (Rating: {row['rating']})" for _, row in top_drugs.iterrows()])
        context_text = f"{system_instruction}\n\nCONTEXT MATCHES:\n{drugs_str}"
    else:
        context_text = system_instruction

    messages = [{"role": "system", "content": context_text}]
    # Append last 3 messages for conversational memory
    for msg in chat_history[-3:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_input})

    # 3. ATTEMPT ONLINE CALL
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.6,
        )
        return response.choices[0].message.content

    except Exception as e:
        # Catches Internet errors, Invalid Token errors, etc.
        print(f"⚠️ Going Offline due to error: {e}")
        return _generate_offline_response(recommended_drugs_df)