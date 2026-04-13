from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from app.agents.v2.Guidelines.v2.prompt_guidelines import PLANNER_PROMPT, WRITER_PROMPT


planner = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)   
writer = ChatOpenAI(model="gpt-4-turbo", temperature=0.6)   

planner_prompt = ChatPromptTemplate.from_messages([
    ("system", PLANNER_PROMPT),
    ("human", "User's selected dairies:\n\n{dairies}")
])

# print("[Planner Expected Variables]:", planner_prompt.input_variables)

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", WRITER_PROMPT),
    ("human", "Genre: {genre}\nTone: {tone}\nStyle: {style}\nNarrator: {narrator}\nThemes: {themes}\nOutline: {outline}")
])

# print("[Writer Expected Variables]:", writer_prompt.input_variables)

writer_chain = writer_prompt | writer | JsonOutputParser()
planner_chain = planner_prompt | planner | JsonOutputParser()


async def build_book_from_dairies(dairies: list[str], user_choices: dict):
    print("[BookAgent]: Started planning")

    plan = await planner_chain.ainvoke({"dairies": "\n\n".join(dairies)})

    if not isinstance(plan, dict):
        print("[Warning] Planner returned non-dict:", plan)
        plan = {"themes": [], "outline": [], "summaries": []}

    writer_input = {
        "genre": user_choices.get("genre", "Memoir"),
        "tone": user_choices.get("tone", "Emotional"),
        "style": user_choices.get("style", "Reflective, first-person"),
        "narrator": user_choices.get("narrator", "The author"),
        "themes": ", ".join(plan.get("themes", ["self-discovery"])),
        "outline": plan.get("outline", [])
    }

    print("[BookAgent]: Writing full book draft...")

    written = await writer_chain.ainvoke(writer_input)

    if not isinstance(written, dict):
        print("[Warning] Writer returned non-dict:", written)
        written = {"book_title": "Untitled", "chapters": [], "closing_note": ""}

    chapters_text = "\n\n---\n\n".join([
        f"Chapter {i+1}: {ch['chapter_title']}\n\n{ch['chapter_body']}"
        for i, ch in enumerate(written.get("chapters", []))
    ])

    final_book = f"""
Title: {written.get('book_title', 'Untitled')}

Genre: {user_choices.get('genre', 'Memoir')}
Tone: {user_choices.get('tone', 'Emotional')}
Style: {user_choices.get('style', 'Reflective, first-person')}
Narrator: {user_choices.get('narrator', 'The author')}

---

{chapters_text}

---

🪶 Closing Note:
{written.get('closing_note', '')}
""".strip()

    print("[BookAgent]: Book generation successful.")
    return {
        "plan": plan,
        "book": written,
        "final_output": final_book
    }
