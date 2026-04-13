import os
import uuid
from datetime import datetime
from fastapi import APIRouter, Request, Form, File, UploadFile, HTTPException, Depends
from typing import Optional
from groq import Groq
import logging
from dotenv import load_dotenv

from app.validators.chat_validator import is_personal_or_emotional
from app.ml_models.model.run_model import chat_context_lock   
from app.services.s3_service import upload_file_to_s3
from app.agents.v3.Guidelines.prompt_guidelines import SYSTEM_PROMPT
from app.utils.cost_models import cost_model
from app.ml_models.model.train_model import train_model as train_conversational_model
from app.ml_models.model.test_model import test_model as test_conversational_model

import pillow_heif
from PIL import Image
import io
from pydub import AudioSegment

SUPPORTED_AUDIO_TYPES = [
    "audio/m4a",
    "audio/mp4",
    "audio/aac",
    "audio/x-m4a",   
    "audio/x-caf",
    "audio/caf",
    "audio/3gpp",
    "audio/3gpp2",
    "audio/amr",
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",   # mp3
    "audio/webm",
    "audio/ogg",
]

def convert_heic_to_jpeg(file_bytes):
    heif = pillow_heif.read_heif(file_bytes)
    img = Image.frombytes(heif.mode, heif.size, heif.data)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG")
    return buffer.getvalue()

def convert_any_audio_to_wav(file_bytes, input_fmt):
    audio = AudioSegment.from_file(io.BytesIO(file_bytes), format=input_fmt)
    buf = io.BytesIO()
    audio.export(buf, format="wav")
    return buf.getvalue()



load_dotenv()
logger = logging.getLogger(__name__)
client = Groq()

router = APIRouter()

def current_date_str():
    return datetime.now().strftime("%Y-%m-%d")

@router.post("/chat")
async def chat(
    request: Request,
    message: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None),
    tts: bool = Form(False)
):
    try:
        base_url = str(request.base_url).replace("http://", "https://")
        date = current_date_str()
        # Guardrail
        if message:
            logger.debug(f"Mesage: {message}")
            if not is_personal_or_emotional(message):
                return {
                    "reply": "I’m here only to talk about your emotions, personal situations, and daily reflections.",
                    "guardrail_block": "word-level",
                    "layer": "primary layer",
                    "date": date,
                }
            

            if  not chat_context_lock(message):
                return {
                    "reply": (
                        "I’m here only to talk about your emotions, personal situations, "
                        "and daily reflections. I can't respond to this topic."
                    ),
                    "guardrail_block": "Intent classifier",
                    "date": date,
                }



        user_conv = False
        context = user_conv.get("context", []) if user_conv else []
        audio_transcription = None 
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        if context:
            messages.extend(context)

        image_url = None
        audio_url = None
        MAX_SIZE = 20 * 1024 * 1024

        if image:
            
            file_bytes = await image.read()

            # HEIC FIX
            if image.content_type in ["image/heic", "image/heif"]:
                 file_bytes = convert_heic_to_jpeg(file_bytes)

            if len(file_bytes) > MAX_SIZE:
                raise HTTPException(400, "File too large")

            image_url = upload_file_to_s3(
                file_bytes=file_bytes,
                filename=image.filename,
                folder="conversation_images",
                content_type=image.content_type
            )

            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": message or "Here is something I experienced today."},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            })
        
        elif audio:

                # file_bytes = await audio.read()
                # ctype = audio.content_type
                
                # if ctype in ["audio/x-m4a", "audio/mp4"]:
                #     ctype = "audio/m4a"

                # format_map = {
                #     "audio/m4a": "m4a",
                #     "audio/mp4": "m4a",
                #     "audio/aac": "aac",
                #     "audio/x-m4a": "m4a",
                #     "audio/x-caf": "caf",
                #     "audio/caf": "caf",
                #     "audio/3gpp": "3gp",
                #     "audio/3gpp2": "3gp",
                #     "audio/amr": "amr",
                #     "audio/mpeg": "mp3",  
                #     "audio/wav": "wav",
                #     "audio/x-wav": "wav",
                #     "audio/ogg": "ogg",
                #     "audio/webm": "webm",
                # }

                # input_format = format_map.get(ctype)

                # if not input_format:
                #     raise HTTPException(400, f"Unsupported audio type: {ctype}")


                # if input_format == "mp3":
                    
                #     pass

                # else:
                #     try:
                #         file_bytes = convert_any_audio_to_wav(file_bytes, input_format)
                #         ctype = "audio/wav"
                #         #print(f"Converted {input_format} → wav")

                #     except Exception as e:
                #         # print(" Audio conversion failed:", str(e))
                #         # fallback: try sending original bytes anyway
                #         pass


                # if len(file_bytes) > MAX_SIZE:
                #     raise HTTPException(400, "File too large")


                # audio_url = upload_file_to_s3(
                #     file_bytes=file_bytes,
                #     filename=audio.filename or "audio.wav",
                #     folder="conversation_audios",
                #     content_type=ctype
                # )


                # buffer = BytesIO(file_bytes)
                # buffer.name = "audio.wav" if ctype == "audio/wav" else audio.filename

                # transcription = client.audio.transcriptions.create(
                #     model="gpt-4o-mini-transcribe",
                #     file=buffer
                # )

                # text = transcription.text.strip()
                # audio_transcription = text
                # messages.append({"role": "user", "content": text})
                pass

        elif message:
            messages.append({"role": "user", "content": message})

        else:
            raise HTTPException(400, "Message, image, or audio is required")

        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages
        )

        model = completion.model
        usage = completion.usage
        
        llm_data = await cost_model(usage, model)

        reply = completion.choices[0].message.content
        messages.append({"role": "assistant", "content": reply})

        MAX_MESSAGES = 20
        messages = messages[-MAX_MESSAGES:]

        clean_messages = [msg for msg in messages if msg["role"] != "system"]

        if audio_transcription:
            message = audio_transcription

        if tts:
            # speech = client.audio.speech.create(
            #     model="gpt-4o-mini-tts",
            #     voice="alloy",
            #     input=reply
            # )

            # audio_data = speech.read()
            # filename = f"{uuid.uuid4()}.mp3"
            # reply_audio_url = upload_file_to_s3(
            #     file_bytes=audio_data,
            #     filename=filename,
            #     folder="conversation_audios",
            #     content_type="audio/mpeg"
            # )

            return {
                "reply": "Audio model is yet come.",
                "type": "audio",
                "date": date,
                "image_url": image_url
            }
    
        response = {
            
            "reply": reply,
            "type": "text",
            "date": date,
            "image_url": image_url,
            "audio_url": audio_url,
            "Usage": llm_data
        }
        if audio_transcription:
            response["audio_transcription"] = audio_transcription
        return response

    except Exception as e:
        logger.error(f"[ChatAPI] Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
@router.get("/train-model")
async def train_model(request: Request):
    try:
        status = train_conversational_model()
        return { "status": True, "message": "Model trained successfully" if status else "Model trained failed", "data": None}
    except Exception as e:
        logger.error(f'Failed to train the model')
        raise HTTPException(500, "Model trained failed")
@router.post("/test-model")
async def test_model(request: Request):
    try:
        result = test_conversational_model()
        return { "status": True, "message": "Model tested successfully", "data": result}
    except Exception as e:
        logger.error(f'Failed to train the model')
        raise HTTPException(500, "Model test failed")
    
        

    

    