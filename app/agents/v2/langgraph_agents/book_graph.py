from langgraph.graph import StateGraph, END
from bson import ObjectId
from datetime import datetime
from app.config.config import book_collection, now
from app.agents.v2.langchain_agents.book_chain import build_book_from_dairies
from app.database.dairy_entries_crud import update_dairy_entry

class BookState(dict):
    user_id: str
    dairies: list
    user_choices: dict
    book_result: dict

async def extract_dairy_texts_node(state: BookState) -> BookState:

    print(f'[BookAgent]: Started extracting dairies')
    raw_dairies = state["dairies"]
    if not raw_dairies:
        raise ValueError("No diary documents provided.")

    extracted = []
    for doc in raw_dairies:
        if "_id" in doc:
            dairy_id = str(doc["_id"])
            await update_dairy_entry(dairy_id,state["user_id"],{"book_generated": True})
        if "dairy_entry_body" in doc:
            extracted.append(doc["dairy_entry_body"])
        else:
            raise ValueError(f"Missing 'dairy_entry_body' in doc: {doc}")

    state["dairies"] = extracted
    return state

async def generate_book_node(state: BookState) -> BookState:
    print(f'[BookAgent]: Started Book Generation')
    result = await build_book_from_dairies(
        dairies=state["dairies"],
        user_choices=state["user_choices"]
    )
    state["book_result"] = result
    print(f'[BookAgent]: Book generation successful.')
    return state

async def save_book_node(state: BookState) -> BookState:
    book_result = state["book_result"]
    
    book_data = {
        "user_id": ObjectId(state["user_id"]),
        "title": book_result["book"]["book_title"],
        "themes": book_result["plan"].get("themes", []),
        "chapters": book_result["book"]["chapters"],
        "closing_note": book_result["book"].get("closing_note", ""),
        "final_output": book_result["final_output"],
        "created_at": now,
        "genre": state["user_choices"]["genre"],
        "author": state["user_choices"]["author"],
    }

    result = await book_collection.insert_one(book_data)
    print(f'[BookAgent]: Saved to database')
    state["book_result"]["db_id"] = str(result.inserted_id)
    return state

def build_graph():
    graph = StateGraph(BookState)
    graph.add_node("extract_dairy_texts", extract_dairy_texts_node)
    graph.add_node("generate_book", generate_book_node)
    graph.add_node("save_book", save_book_node)

    graph.set_entry_point("extract_dairy_texts")
    graph.add_edge("extract_dairy_texts", "generate_book")
    graph.add_edge("generate_book", "save_book")
    graph.add_edge("save_book", END)

    return graph.compile()

async def build_book_graph( user_id: str, dairies: list, genre: str, title: str, author: str):

    graph = build_graph()
    initial_state = BookState(
        user_id=user_id,
        dairies=dairies,
        user_choices={
            "genre": genre,
            "book_title": title,
            "author": author,
        },
    )

    final_state = await graph.ainvoke(initial_state)
    return final_state["book_result"]
