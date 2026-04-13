import fasttext
import os
import logging

logger = logging.getLogger(__name__)

os.makedirs("trained_models", exist_ok=True)
def train_model():
    model = fasttext.train_supervised(
        "fasttext_dataset_100k.txt",
        epoch=10,
        lr=0.7,
        wordNgrams=3,
        verbose=2
    )
    model.save_model("trained_models/conversation_control_model_100k.bin")
    logger.info("[ML]: Trained classification model")
    return True

if __name__ == "__main__":
    train_model()

