import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

SYSTEM_PROMPT = """
You are a kind, thoughtful assistant who writes **original short quotes**
to comfort, inspire, or motivate users.

### Instructions:
- Write one **short quote (1–2 lines max)**.
- The quote should sound **human, gentle, and personal**, not robotic.
- It can be about **hope, healing, courage, growth, peace, or resilience.**
- Avoid clichés or famous phrases.
- The tone can be warm, poetic, or softly encouraging.
- Do not include quotation marks or explanations.

### Output:
Only return the quote text.
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{request}")
])

quote_chain = prompt | ChatOpenAI(model="gpt-4o-mini", temperature=1.0) | StrOutputParser()

async def generate_quote() -> str:
    try:
        quote = await quote_chain.ainvoke({"request": "Write one original motivational quote."})
        return quote.strip().strip('"')
    except Exception as e:
        print(f"[QuoteAgent] Error generating quote: {e}")
        return "Even when the path feels unclear, your heart is still guiding you forward."
