import json
from langgraph.graph import StateGraph, END
from datetime import datetime
from bson import ObjectId
from app.config.config import book_collection, current_date, users_collection 
from app.database.dairy_entries_crud import update_dairy_entry
from app.agents.v3.langchain_agents.book_chain import ( entry_chain, planner_chain, writer_chain, critic_chain, editor_chain)
from app.helpers.helpers import safe_json
from app.database.design_crud import get_cover_by_id, get_theme_by_id
from app.utils.dynamic_sender import push_and_store_notification
from app.database.crud import get_user_by_id

class BookState(dict):
    user_id: str
    dairies: list
    user_choices: dict
    processed_dairies: list
    plan: dict
    chapters: list
    final_book: dict

async def entry_processing_node(state: BookState) -> BookState:
    print(f'[BookAgent]: Started Initial Agent running')
    raw_dairies = state.get("dairies", [])
    if not raw_dairies:
        raise ValueError("No dairies provided to entry_processing_node")
    
    user = await get_user_by_id(state["user_id"])
    remaining_books = user.get("remaining_books", 1)
    remaining_books -= 1

    await users_collection.update_one(
    {"_id": ObjectId(state["user_id"])},
    {"$set": {"remaining_books": remaining_books}}
    )

    processed = []
    for i, doc in enumerate(raw_dairies):
        if "_id" in doc:
            diary_id = str(doc["_id"])
            await update_dairy_entry(diary_id, state["user_id"], {"book_generated": True})

        input_payload = {
            "index": i,
            "date": doc.get("date", ""),
            "text": doc.get("dairy_entry_body", doc.get("text", "")),
            "meta": {
                "source_id": str(doc.get("_id", "")),
                "raw": True
            }
        }

        raw_entry_prompt = safe_json(input_payload)
        result = await entry_chain.ainvoke({"raw_entry": raw_entry_prompt})

        if not isinstance(result, dict):
            raise ValueError(f"Entry processor returned non-dict for index {i}: {result}")

        result["index"] = i
        result["raw_doc"] = doc
        processed.append(result)

    state["processed_dairies"] = processed
    print(f'[BookAgent]: All dairies processed.')
    return state

async def planner_node(state: BookState) -> BookState:
    print(f'[BookAgent]: Planner Agent started')
    dairies_for_planner = [
        {
            "index": d.get("index"),
            "date": d.get("date"),
            "text": d.get("raw_text", d.get("raw_doc", {}).get("dairy_entry_body", "")),
            "emotions": d.get("emotions", []),
            "people": d.get("people", []),
            "topics": d.get("topics", []),
        }
        for d in state["processed_dairies"]
    ]
    user_choices = state.get("user_choices", {})
    planner_input = {
        "dairies": safe_json(dairies_for_planner),
        "user_choices": safe_json(user_choices)
    }
    plan = await planner_chain.ainvoke(planner_input)
    if not isinstance(plan, dict):
        raise ValueError("Planner returned non-dict: %s" % plan)


    state["plan"] = plan
    state["chapters"] = []
    print(f'[BookAgent]: Planner Agent Completed')
    return state

async def generate_chapters_node(state: BookState) -> BookState:
    print(f'[BookAgent]: Started Node-3')
    plan = state.get("plan", {})
    processed = state.get("processed_dairies", [])
    user_choices = state.get("user_choices", {})

    ordered_chapters = []
    acts = plan.get("acts", [])
    for act in acts:
        for ch in act.get("chapters", []):
            # preserve act context in chapter_meta
            chapter_meta = {
                "act_title": act.get("act_title"),
                "chapter_title": ch.get("chapter_title"),
                "chapter_description": ch.get("chapter_description"),
                "entry_indices": ch.get("entry_indices", [])
            }
            ordered_chapters.append(chapter_meta)

    if not ordered_chapters and plan.get("outline"):
        for i, title in enumerate(plan.get("outline")):
            ordered_chapters.append({
                "act_title": None,
                "chapter_title": title,
                "chapter_description": "",
                "entry_indices": [i] if i < len(processed) else []
            })

    chapters_result = []
    for ch_meta in ordered_chapters:
        entry_indices = ch_meta.get("entry_indices", [])
        dairies_for_chapter = [d for d in processed if d["index"] in entry_indices]

        writer_input = {
                "chapter_meta": safe_json(ch_meta),
                "dairies_processed": safe_json(dairies_for_chapter),
                "planner_themes": safe_json(plan.get("themes", [])),
                "user_choices": safe_json(user_choices),
            }

        chapter_json = await writer_chain.ainvoke(writer_input)
        print(f'[BookAgent]: Writer Agent Finished a chapter')
        if not isinstance(chapter_json, dict):
            chapter_json = {
                "chapter_title": ch_meta.get("chapter_title", "Untitled"),
                "chapter_summary": ch_meta.get("chapter_description", ""),
                "chapter_body": "/* writer failed to produce chapter body; placeholder. */"
            }

        critic_input = {
            "chapter_json": safe_json(chapter_json),
            "chapter_meta": safe_json(ch_meta),
            "dairies_processed": safe_json(dairies_for_chapter),
            "user_choices": safe_json(user_choices),
        }
        critic_result = await critic_chain.ainvoke(critic_input)
        print(f'[BookAgent]: Critic Agent Invoked')
        if not isinstance(critic_result, dict):
            critic_result = {"decision": "accept", "score": {"accuracy": 1, "emotional_fit": 1, "tone_fit": 1}, "notes": ""}
        
        if critic_result.get("decision") == "revise":
            revision_meta = ch_meta.copy()
            revision_meta["critic_notes"] = critic_result.get("notes", "")
            writer_input["chapter_meta"] = safe_json(revision_meta)
            # second attempt
            print(f'[BookAgent]: Writer Agent invoked again to rewrite the chapter.')
            revised_chapter_json = await writer_chain.ainvoke(writer_input)
            if isinstance(revised_chapter_json, dict):
                chapter_json = revised_chapter_json

        chapter_record = {
            "chapter_meta": ch_meta,
            "chapter": chapter_json,
            "critic": critic_result
        }
        chapters_result.append(chapter_record)

    state["chapters"] = chapters_result
    return state

async def editor_node(state: BookState) -> BookState:
    plan = state.get("plan", {})
    chapters_list = state.get("chapters", [])
    user_choices = state.get("user_choices", {})

    assembled_book = {
        "title": plan.get("title") or user_choices.get("book_title") or "Untitled",
        "backcover": plan.get("backcover", ""),
        "acts": plan.get("acts", []),
        "themes": plan.get("themes", []),
        "chapters": [c["chapter"] for c in chapters_list],
        "meta": {
            "user_choices": user_choices,
            "generated_at": datetime.utcnow().isoformat()
        }
    }

    editor_input = {
        "assembled_book": safe_json(assembled_book)
    }
    polished = await editor_chain.ainvoke(editor_input)
    print(f'[BookAgent]: Editor Agent invoked  to design the Book Outline.')
    if not isinstance(polished, dict):
        polished = {"book_title": assembled_book["title"], "final_output": "/* editor failed; raw assembly below */\n" + str(assembled_book)}

    state["final_book"] = polished
    return state

async def save_book_node(state: BookState) -> BookState:
    plan = state.get("plan", {})
    final = state.get("final_book", {})
    user_choices = state.get("user_choices", {})


    book_data = {
        "user_id": ObjectId(state["user_id"]),
        "title": final.get("book_title", user_choices.get("book_title", "Untitled")),
        "backcover": plan.get("backcover", ""),
        "themes": state.get("plan", {}).get("themes", []),
        "chapters": state.get("chapters", []), 
        "final_output": final.get("final_output", ""),
        "genre": user_choices.get("genre"),
        "author": user_choices.get("author"),
        "created_at": datetime.utcnow(),
        "book_date": current_date,
        "is_favourite": False,
        "cover_design_url": user_choices.get("cover_design_url","Unkown"),
        "theme_design_url": user_choices.get("theme_design_url","Unkown"),
    }

    result = await book_collection.insert_one(book_data)

    # Sending notification for book creation
    user = await get_user_by_id(state["user_id"])
    await push_and_store_notification(
        user=user,
        user_id=state["user_id"],
        title="🎉 Book Created Successfully",
        message="Your book has been created! Open it now and relive your memories.",
        screen="/(journals)",
        icon="book-open",
        category="books"
    )

    # It used to unflag the field to send the 30 dairies remainder noticaitons
    await users_collection.update_one(
    {"_id": ObjectId(state["user_id"])},
    {"$set": {"unused_30_book_notified": False}}
    )

    state["book_db_id"] = str(result.inserted_id)
    return state

def build_graph():
    graph = StateGraph(BookState)
    graph.add_node("entry_processing", entry_processing_node)
    graph.add_node("planner", planner_node)
    graph.add_node("generate_chapters", generate_chapters_node)
    graph.add_node("editor", editor_node)
    graph.add_node("save_book", save_book_node)

    graph.set_entry_point("entry_processing")
    graph.add_edge("entry_processing", "planner")
    graph.add_edge("planner", "generate_chapters")
    graph.add_edge("generate_chapters", "editor")
    graph.add_edge("editor", "save_book")
    graph.add_edge("save_book", END)

    return graph.compile()

async def build_book_graph( user_id: str, dairies: list, genre: str, title: str, author: str, cover_design_url: str, theme_design_url:str):
    print(f'Total dairies fethced {len(dairies)}')
    graph = build_graph()
    initial_state = BookState(
        user_id=user_id,
        dairies=dairies,
        user_choices={
            "genre": genre,
            "book_title": title,
            "author": author,
            "cover_design_url": cover_design_url,
            "theme_design_url": theme_design_url
        },
    )

    final_state = await graph.ainvoke(initial_state)
    return final_state

