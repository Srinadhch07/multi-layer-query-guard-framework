import fasttext
import logging
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def plot_metrics(report_dict, save_path="results_chart.png"):
    labels = []
    precision = []
    recall = []
    f1 = []

    for label, metrics in report_dict.items():
        if label in ["accuracy", "macro avg", "weighted avg"]:
            continue
        labels.append(label.replace("__label__", ""))
        precision.append(metrics["precision"])
        recall.append(metrics["recall"])
        f1.append(metrics["f1-score"])

    x = np.arange(len(labels))
    width = 0.25

    plt.figure()
    plt.bar(x - width, precision, width, label="Precision")
    plt.bar(x, recall, width, label="Recall")
    plt.bar(x + width, f1, width, label="F1 Score")

    plt.xticks(x, labels, rotation=20)
    plt.legend()
    plt.title("Classification Metrics per Class")

    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

    logger.info(f"[ML TEST]: Metrics chart saved -> {save_path}")


def plot_confusion_matrix(cm, labels, save_path="confusion_matrix.png"):
    plt.figure()
    disp = ConfusionMatrixDisplay(confusion_matrix=np.array(cm), display_labels=labels)
    disp.plot()

    plt.title("Confusion Matrix")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

    logger.info(f"[ML TEST]: Confusion matrix saved -> {save_path}")


def test_model(
    model_path: str = "trained_models/conversation_control_model_100k.bin",
    test_file: str = "test_dataset.txt",
    top_k: int = 1
):
    try:
        logger.info("[ML TEST]: Loading model...")
        model = fasttext.load_model(model_path)

        logger.info("[ML TEST]: Running FastText evaluation...")
        n, precision, recall = model.test(test_file, k=top_k)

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

        cm = confusion_matrix(y_true, y_pred)

        labels = sorted(list(set(y_true)))

        data = {
            "samples": n,
            "precision_at_k": precision,
            "recall_at_k": recall,
            "accuracy": precision,

            "f1_macro": report_dict["macro avg"]["f1-score"],
            "f1_weighted": report_dict["weighted avg"]["f1-score"],

            "per_class": report_dict,
            "confusion_matrix": cm.tolist()
        }

        plot_metrics(report_dict, "results_chart.png")
        plot_confusion_matrix(cm, labels, "confusion_matrix.png")

        # --- Logging ---
        logger.info(f"[ML TEST RESULT - SUMMARY]: {data}")
        logger.info(f"\n[ML TEST REPORT]\n{report_str}")

        return data

    except Exception as e:
        logger.error(f"[ML ERROR]: {e}")
        raise


if __name__ == "__main__":
    result = test_model(top_k=1)
    logging.info(f"Results summary:")
    print({
        "accuracy": result["accuracy"],
        "f1_macro": result["f1_macro"],
        "f1_weighted": result["f1_weighted"]
    })