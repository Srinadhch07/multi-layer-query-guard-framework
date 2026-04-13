import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

load_dotenv()
async def generate_random_quote(model_name: str = "gpt-4o-mini") -> str:
    
    system_prompt = """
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
        ("system", system_prompt),
        ("human", "Write one original motivational quote.")
    ])

    try:

        chain = prompt | ChatOpenAI(model=model_name, temperature=1.0) | StrOutputParser()
        quote = await chain.ainvoke({})
        return quote.strip().strip('"')

    except Exception as e:
        print(f"Error generating random quote: {e}")
        return "Even when the path feels unclear, your heart is still guiding you forward."
