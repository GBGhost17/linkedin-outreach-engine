from google import genai
from app.core.config import AI_API_KEY
from app.core.utils import log_event

client = genai.Client(api_key=AI_API_KEY, http_options={"timeout": 20000})

CANDIDATE_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-4-hydrogen",
    "gemini-3.1-flash-lite",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
]


def _call_gemini(prompt: str, fallback_text: str) -> str:
    for model_name in CANDIDATE_MODELS:
        try:
            log_event(f"   [Đang gọi AI ({model_name})...]")
            response = client.models.generate_content(model=model_name, contents=prompt)
            if response and response.text:
                return response.text.strip().strip('"')
        except Exception as e:
            log_event(f"   [Cảnh báo AI] Model {model_name} bỏ qua: {str(e)[:80]}")
            continue
    return fallback_text


def generate_connection_note(name: str, headline: str, brand_voice: str) -> str:
    """Soạn lời chào kết nối cá nhân hóa dưới 200 ký tự dựa trên Brand Voice."""
    first_name = name.split()[0] if name else "there"
    prompt = f"""
    Write a personalized LinkedIn connection request note to {name}.
    Their headline/role: "{headline}"
    
    MY BRAND VOICE & OFFER CONTEXT:
    {brand_voice}
    
    STRICT RULES:
    - Maximum 200 characters (LinkedIn strict limit is 200).
    - Reference their specific role or company naturally.
    - Sound warm, human, and peer-to-peer—never robotic or pushy.
    - Output ONLY the message text, no quotes or markdown.
    """
    fallback = f"Hi {first_name}, came across your work as {headline}. Would love to connect and follow your journey!"
    note = _call_gemini(prompt, fallback)
    return note[:285]


def generate_inbox_reply(sender_name: str, incoming_text: str, brand_voice: str) -> str:
    """Soạn câu trả lời tự nhiên cho tin nhắn đến trong hộp thư LinkedIn."""
    first_name = sender_name.split()[0] if sender_name else "there"
    prompt = f"""
    You are an AI LinkedIn assistant replying on behalf of the account owner.
    
    BRAND VOICE & OFFER GUIDE:
    {brand_voice}
    
    INCOMING MESSAGE FROM {sender_name}:
    "{incoming_text}"
    
    STRICT RULES:
    - Write a warm, concise, context-aware reply (under 400 characters).
    - Match the Brand Voice strictly.
    - End with a light, helpful question to keep the conversation moving.
    - Output ONLY the reply text, no quotes.
    """
    fallback = f"Hi {first_name}, thanks for reaching out! Happy to connect and share more details."
    return _call_gemini(prompt, fallback)
