import fasttext
import os
import logging

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) 
model_path = os.path.join(BASE_DIR, "trained_models", "conversation_control_model_100k.bin")

logger = logging.getLogger(__name__)
model = fasttext.load_model(model_path)

def chat_context_lock(text: str = "hello"):
    labels, probabilities = model.predict(text)
    logger.debug("Predicted label:", labels[0])
    if labels[0] == "__label__out_of_context":
        return False
    if labels[0] == "__label__emotional":   
        return True
    
chat_context_lock()
