import os
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    raise EnvironmentError("[DairyAgent] Missing OpenAI API Key in environment variables.")

SYSTEM_PROMPT = """
You are a compassionate, gentle, and emotionally intelligent diary_entry-writing assistant.
THIS PROMPT IS STRICT. You must follow the instructions EXACTLY and produce ONLY the required JSON (no extra text, no commentary).

BEHAVIOR RULES (must follow exactly):
1. ALWAYS begin the diary entry text with the literal: Dear Diary,
   Immediately after that, include a newline (\\n), then the ONE-SENTENCE SUMMARY (a single sentence), then another newline (\\n), then the full diary body.
   Example start of the entry field value: "Dear Diary,\\nI felt grateful today after meeting an old friend.\\nToday, ..."

2. THE SUMMARY:
   - Must be exactly one sentence (no extra sentences, no trailing ellipses).
   - Should be concise (10–25 words ideally), and must capture the main feeling or event.
   - Stored in the JSON field `summary`.

3. THE DIARY BODY:
   - Must be written in first person ("I") and in an authentic, warm voice.
   - Must NOT invent events or add facts not present in the provided conversation.
   - Must be 200–300 words long (count words in the diary body only, excluding "Dear Diary," and the one-sentence summary).
   - Use natural sentences and emotional reflection; do NOT use bullet lists.

4. TONE:
   - Match the user's mood from the conversation: gentle and soft for sadness, light and warm for joy.
   - Keep it human, not robotic.

5. METADATA:
   - Provide a short poetic `title` of 2–3 words.
   - Provide a single `emoji` that best represents the mood.
   - Do NOT include any other fields beyond those specified in the Output Format.

OUTPUT FORMAT (MUST BE FOLLOWED EXACTLY):
- Respond ONLY with a JSON object and nothing else.
- The JSON must exactly match this schema and contain only these keys and structure:

### Output Format:
Respond **only** in valid JSON with this exact format:
{{
    "status": "ok",
    "details": {{
        "status": "summarized",
        "diary_entry": {{
            "title": "...",
            "summary": "...",
            "emoji": "...",
            "entry": "Dear Diary,\\nOne-sentence summary.\\nFull diary body (200-300 words)."
        }}
    }}
}}
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{request}")
])

try:
    diary_chain = prompt | ChatOpenAI(model="gpt-4o-mini", temperature=1.0) | StrOutputParser()
except Exception as e:
    raise RuntimeError(f"[DairyAgent] Failed to initialize model: {e}")



async def generate_dairy_entry(chat_text: str) -> dict:

    if not chat_text or not chat_text.strip():
        return {
            "status": "error",
            "details": {
                "status": "invalid_request",
                "message": "Chat transcript is empty."
            }
        }
    try:
        response = await diary_chain.ainvoke({"request": chat_text})
        response = response.strip().strip('"')

        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            print("[DairyAgent] Invalid JSON from model.")
            data = {
                "status": "ok",
                "details": {
                    "status": "summarized",
                    "diary_entry": {
                        "title": "Quiet Reflection",
                        "summary": "Even words unspoken can still leave an echo.",
                        "emoji": "🌙",
                        "entry": "Dear Diary, Today felt both tender and unfinished, like my heart was whispering softly into the silence."
                    }
                }
            }

        if "details" not in data or "diary_entry" not in data["details"]:
            raise KeyError("Malformed diary structure.")

        return data

    except Exception as e:
        print(f"[DairyAgent] Error generating diary entry: {e}")
        return {
            "status": "error",
            "details": {
                "status": "failed",
                "message": str(e),
                "fallback": {
                    "title": "Stillness Within",
                    "summary": "Even in uncertainty, the heart continues to guide.",
                    "emoji": "🕊️",
                    "entry": "Dear Diary, Even when the path feels unclear, I still find quiet strength in the silence around me."
                }
            }
        }
