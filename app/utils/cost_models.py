from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)

def normalize_model(model: str) -> str:

    if model.startswith("gpt-4o"):
        return "gpt-4o"
    if model.startswith("gpt-4-turbo"):
        return "gpt-4-turbo"
    if model.startswith("gpt-4"):
        return "gpt-4"
    if model.startswith("gpt-3.5-turbo"):
        return "gpt-3.5-turbo"

    return model 

async def cost_model(usage, model):
    try:
        logger.debug(f"[COST MODEL]: ACTIVATED")
        prompt_tokens = usage.prompt_tokens
        total_tokens = usage.total_tokens
        completion_tokens = usage.completion_tokens

        model = normalize_model(model)

        PRICING = {
            "gpt-4o": {
                "input": 0.005,      
                "output": 0.015
            },

            "gpt-4o-mini": {
                "input": 0.00015,
                "output": 0.0006
            },

            "gpt-4-turbo": {
                "input": 0.01,
                "output": 0.03
            },

            "gpt-4-1106-preview": {  
                "input": 0.01,
                "output": 0.03
            },


            "gpt-4": {
                "input": 0.03,
                "output": 0.06
            },

            "gpt-4-32k": {
                "input": 0.06,
                "output": 0.12
            },

            "gpt-3.5-turbo": {
                "input": 0.0010,
                "output": 0.0020
            },

            "gpt-3.5-turbo-0125": {
                "input": 0.0005,
                "output": 0.0015
            },

            "gpt-3.5-turbo-1106": {
                "input": 0.0010,
                "output": 0.0020
            },"openai/gpt-oss-120b":{
                "input": 0.008,
                "output": 0.0016
            }
        }

        cost = (
            (prompt_tokens / 1000) * PRICING[model]["input"] +
            (completion_tokens / 1000) * PRICING[model]["output"]
        )

        data = {
            "prompt_tokens": prompt_tokens, 
            "output_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "cost": cost
        }
        return data
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Internal error in cost_model(): {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

