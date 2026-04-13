import fasttext
import logging
from sklearn.metrics import classification_report, confusion_matrix

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def test_model(
    model_path: str = "trained_models/conversation_control_model_100k.bin",
    test_file: str = "test_dataset.txt",
    top_k: int = 1
):
    try:
        logger.info("[ML TEST]: Loading model...")
        model = fasttext.load_model(model_path)

        # --- FastText built-in test ---
        logger.info("[ML TEST]: Running FastText evaluation...")
        n, precision, recall = model.test(test_file, k=top_k)

        # --- Manual evaluation for richer metrics ---
        logger.info("[ML TEST]: Running detailed evaluation...")
        y_true, y_pred = [], []

        with open(test_file, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(" ")
                if len(parts) < 2:
                    continue

                true_label = parts[0]
                text = " ".join(parts[1:])

                pred_labels, probs = model.predict(text, k=1)

                y_true.append(true_label)
                y_pred.append(pred_labels[0])

        # --- Metrics ---
        report_dict = classification_report(y_true, y_pred, output_dict=True)
        report_str = classification_report(y_true, y_pred)

        cm = confusion_matrix(y_true, y_pred).tolist()

        data = {
            "samples": n,
            "precision_at_k": precision,
            "recall_at_k": recall,
            "accuracy": precision,  # FastText definition

            "f1_macro": report_dict["macro avg"]["f1-score"],
            "f1_weighted": report_dict["weighted avg"]["f1-score"],

            "per_class": report_dict,
            "confusion_matrix": cm
        }

        # --- Logging ---
        logger.info(f"[ML TEST RESULT - SUMMARY]: {data}")
        logger.info(f"\n[ML TEST REPORT]\n{report_str}")
        logger.info(f"[ML TEST CONFUSION MATRIX]:\n{cm}")

        return data

    except Exception as e:
        logger.error(f"[ML ERROR]: {e}")
        raise


if __name__ == "__main__":
    result = test_model(top_k=1)
    print("Results summary:")
    print({
        "accuracy": result["accuracy"],
        "f1_macro": result["f1_macro"],
        "f1_weighted": result["f1_weighted"]
    })