from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from app.agents.v3.Guidelines.prompt_guidelines  import (
    PLANNER_PROMPT,
    ENTRY_PROCESSOR_PROMPT,
    CHAPTER_WRITER_PROMPT,
    CRITIC_PROMPT,
    EDITOR_PROMPT,
)


entry_model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)
planner_model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
writer_model = ChatOpenAI(model="gpt-4-turbo", temperature=0.6)
critic_model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
editor_model = ChatOpenAI(model="gpt-4-turbo", temperature=0.3)


json_parser = JsonOutputParser()


entry_prompt = ChatPromptTemplate.from_messages([
    ("system", ENTRY_PROCESSOR_PROMPT),
    ("human", "{raw_entry}")
])
entry_chain = entry_prompt | entry_model | json_parser


planner_prompt = ChatPromptTemplate.from_messages([
    ("system", PLANNER_PROMPT),
    ("human", "dairies: {dairies}\n\nuser_choices: {user_choices}")
])
planner_chain = planner_prompt | planner_model | json_parser


writer_prompt = ChatPromptTemplate.from_messages([
    ("system", CHAPTER_WRITER_PROMPT),
    ("human", "chapter_meta: {chapter_meta}\ndairies_processed: {dairies_processed}\nplanner_themes: {planner_themes}\nuser_choices: {user_choices}")
])
writer_chain = writer_prompt | writer_model | json_parser

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", CRITIC_PROMPT),
    ("human", "chapter_json: {chapter_json}\nchapter_meta: {chapter_meta}\ndairies_processed: {dairies_processed}\nuser_choices: {user_choices}")
])
critic_chain = critic_prompt | critic_model | json_parser


editor_prompt = ChatPromptTemplate.from_messages([
    ("system", EDITOR_PROMPT),
    ("human", "assembled_book: {assembled_book}")
])
editor_chain = editor_prompt | editor_model | json_parser


__all__ = [
    "entry_chain",
    "planner_chain",
    "writer_chain",
    "critic_chain",
    "editor_chain"
]
