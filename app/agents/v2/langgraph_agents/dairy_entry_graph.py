from langgraph.graph import StateGraph, END
from app.agents.v2.langchain_agents.dairy_entry_chain import generate_dairy_entry
from app.config.config import dairy_entries_collection, current_date, current_time, yesterday_date
from datetime import datetime, timedelta
from fastapi import HTTPException
from app.database.conversation_crud import read_conversation, update_dairy_entry_status
from app.database.admin_chat_management_crud import get_chat_settings
from app.helpers.helpers import safe_json_loads
from typing import TypedDict, Optional
from app.helpers.timezone_utils import parse_datetime, ist_to_utc, now_utc
from app.utils.dynamic_sender import push_and_store_notification
from app.database.crud import get_user_by_id


class dairy_entriestate(TypedDict):
    user_id: str
    conversation: Optional[dict]
    dairy_entry: Optional[dict]
    status: Optional[str]

graph = StateGraph(dict)

async def fetch_conversations_node(state: dict):
    try:
        user_id = state.get("user_id")
        yesterday = current_date
        convs = await read_conversation(user_id, yesterday)
        if not convs:
            print(f"No conversations found for {yesterday}")
            return {"status": f"No conversations found for {yesterday}", "yesterday": yesterday}
        print(f"[DairyAgent]: Conversation fetch successfull. Moving to next node ")
        return {"status": "ok", "yesterday": yesterday, "conversation": convs, "user_id": user_id}
    
    except Exception as e:
        print(f"Error in fetch_conversations_node(): {e}")
        return {"status": f"Error: {str(e)}"}

async def summarize_node(state: dict):
    try:
        convs = state.get("conversation", [])
        user_id = state.get("user_id")
        if not convs:
            return END

        conversation = ""
        for message in convs.get("history", []):
            conversation += f"{message['role'].capitalize()}: {message['content']}\n"

        word_count = len(conversation.split())
        configuration = await get_chat_settings()
        min_words = configuration.get("min_words",500)

        print(f"[DairyAgent]: Chat word count: {word_count}")

        if word_count < min_words:
            print(f"[DairyAgent]: Conversation too short ({word_count} words). Skipping summarization for user {user_id}.")
            # await update_dairy_entry_status(user_id, current_date, True)
            return END

        result = await generate_dairy_entry(conversation)
        dairy_entry = (result if isinstance(result, str) else getattr(result, "content", str(result)))
        dairy_entry = safe_json_loads(dairy_entry)

        return {"status": "summarized", "dairy_entry": dairy_entry, "user_id": user_id}

    except Exception as e:
        print(f"Error in summarize_node(): {e}")
        return END 

async def save_node(state: dict):
    try:
        if state is END:
            print("[DairyAgent]: Flow ended before save_node, skipping.")
            return {"status": "skipped"}
        
        print(f"[DairyAgent]: Started save_node")
        user_id = state.get("user_id")
        print(f'user_id: {user_id}')

        dairy_entry_data = state.get("dairy_entry", {})

        if "details" in dairy_entry_data and "diary_entry" in dairy_entry_data["details"]:
            dairy_entry = dairy_entry_data["details"]["diary_entry"]
        elif "diary_entry" in dairy_entry_data:
            dairy_entry = dairy_entry_data["diary_entry"]
        else:
            dairy_entry = dairy_entry_data
 
        if not isinstance(dairy_entry, dict) or not dairy_entry:
            print("status: No valid dairy_entry data found")
            return {"status": "No valid dairy_entry data"}

        dairy_entry_title = dairy_entry.get("title", "Unknown")
        dairy_entry_summary = dairy_entry.get("summary", "Unknown")
        emotion = dairy_entry.get("emoji", "unknown")
        dairy_entry_body = dairy_entry.get("entry", "Unknown")
        yesterday = current_date

        await dairy_entries_collection.insert_one({
            "user_id": user_id,
            "dairy_entry_date": yesterday,
            "dairy_entry_title": dairy_entry_title,
            "dairy_entry_summary": dairy_entry_summary,
            "dairy_entry_body": dairy_entry_body,
            "emotion": emotion,
            "auto_generated": True,
            "is_favorite": False,
            "book_generated": False,
            "created_at": now_utc()
        })
        print(f"[DairyAgent]: Updated in database")

        status = await update_dairy_entry_status(user_id, yesterday, True)
        if not status:
            print(f'Unable to update conversation collection')

        print(f'[DairyAgent]: Completed Dairy generation.')
        user = await get_user_by_id(user_id)
        await push_and_store_notification(
                        user=user,
                        user_id=user_id,
                        title="Diary Generated",
                        message="Your diary is generated. click here to check it.",
                        screen="/(tabs)/(journals)",
                        icon="book-open"
                    )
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