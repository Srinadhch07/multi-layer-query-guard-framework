from langgraph.graph import StateGraph, END
from app.agents.v1.langchain_agents.dairy_entry_chain import dairy_entry_chain
from app.config.config import dairy_entries_collection, current_date, current_time, NOW_IST, yesterday_date
from datetime import datetime, timedelta
from fastapi import HTTPException
from app.database.conversation_crud import read_conversation, update_dairy_entry_status
from app.helpers.helpers import safe_json_loads
from typing import TypedDict, Optional
from app.database.crud import get_user_by_id
from app.utils.dairies_count_reminder import notify_when_30_unused_diaries 

class dairy_entriestate(TypedDict):
    user_id: str
    conversation: Optional[dict]
    dairy_entry: Optional[dict]
    status: Optional[str]

graph = StateGraph(dict)

async def fetch_conversations_node(state: dict):
    try:
        user_id = state.get("user_id")
        yesterday = yesterday_date
        convs = await read_conversation(user_id, yesterday)
        if not convs:
            print(f"No conversations found for {yesterday}")
            return {"status": f"No conversations found for {yesterday}", "yesterday": yesterday}
        print(f"STAGE-1: Conversation fetch successfull. Moving to next node ")
        return {"status": "ok", "yesterday": yesterday, "conversation": convs, "user_id": user_id}
    
    except Exception as e:
        print(f"Error in fetch_conversations_node(): {e}")
        return {"status": f"Error: {str(e)}"}

async def summarize_node(state: dict):
    try:
        convs = state.get("conversation", [])
        user_id = state.get("user_id")
        if not convs:
            return {"status": "No conversation to summarize"}
        history = convs["history"]

        conversation = ""
        for message in history:
            combined = f"{message['role'].capitalize()}: {message['content']}\n"
            conversation += combined

        result = await dairy_entry_chain.ainvoke({"chat_history": conversation})

        dairy_entry = (result if isinstance(result, str) else getattr(result, "content", str(result)))

        dairy_entry = safe_json_loads(dairy_entry)
        print(f"STAGE-2 : dairy_entry generation successfull. Moving to next node ")
        return {"status": "summarized", "dairy_entry": dairy_entry, "user_id": user_id}
    
    except Exception as e:
        print(f"Error in summarize_node(): {e}")
        return {"status": f"Error: {str(e)}"}

async def save_node(state: dict):
    try:
        print(f"STAGE-3: Started save_node")
        user_id = state.get("user_id")
        print(f'user_id: {user_id}')

        dairy_entry_data = state.get("dairy_entry", {})

        if "details" in dairy_entry_data and "dairy_entry" in dairy_entry_data["details"]:
            dairy_entry = dairy_entry_data["details"]["dairy_entry"]
        elif "dairy_entry" in dairy_entry_data:
            dairy_entry = dairy_entry_data["dairy_entry"]
        else:
            dairy_entry = dairy_entry_data 

        if not isinstance(dairy_entry, dict) or not dairy_entry:
            print("status: No valid dairy_entry data found")
            return {"status": "No valid dairy_entry data"}

        dairy_entry_title = dairy_entry.get("title", "Unknown")
        dairy_entry_summary = dairy_entry.get("summary", "Unknown")
        emotion = dairy_entry.get("emoji", "unknown")
        yesterday = yesterday_date

        print(f"STAGE-3.1: Inserting into the Database.")
        await dairy_entries_collection.insert_one({
            "user_id": user_id,
            "dairy_entry_date": yesterday,
            "dairy_entry_title": dairy_entry_title,
            "dairy_entry_summary": dairy_entry_summary,
            "emotion": emotion,
            "auto_generated": True
        })
        print(f"STAGE-3.2: Updated in database")

        # It will used to send notification after 30 unused dairies
        updated_user = await get_user_by_id(user_id)
        await notify_when_30_unused_diaries(updated_user)


        status = await update_dairy_entry_status(user_id, yesterday, True)
        if not status:
            print(f'Unable to update conversation collection')

        print(f'STGE-3.3: Completed with dairy_entry generation nodes successfully.')
        return {"status": "saved"}
    
    except Exception as e:
        print(f"Error in save_node(): {e}")
        return {"status": f"Error: {str(e)}"}

graph.add_node("fetch_conversations", fetch_conversations_node)
graph.add_node("summarize", summarize_node)
graph.add_node("save", save_node)

graph.set_entry_point("fetch_conversations")
graph.add_edge("fetch_conversations", "summarize")
graph.add_edge("summarize", "save")

dairy_entry_app = graph.compile()
