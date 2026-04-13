# Multi-Layer Query Guard Framework for Stateless LLMs

A lightweight, production-ready framework to control, filter, and enforce domain boundaries on user queries before they reach a Large Language Model (LLM).

---

## 🚀 Overview

This project implements a **three-layer query control pipeline** designed for stateless LLM deployments. It prevents out-of-domain, malicious, or irrelevant queries from reaching the LLM, reducing cost and improving response quality.

### Why this matters

* LLM APIs are **stateless** → no built-in control over user intent
* Every API call costs money 💸
* Users can easily send irrelevant or harmful queries

👉 This framework acts as a **pre-LLM guardrail system**.

---

## 🧠 Architecture

```
User Query
   ↓
Layer 1 → Word-Level Filter
   ↓
Layer 2 → Semantic Intent Classifier
   ↓
Layer 3 → LLM Guardrail Prompt
   ↓
LLM API Call
```

### 🔹 Layer 1: Word-Level Filter

* Rule-based keyword filtering
* Blocks obvious out-of-domain queries
* Ultra-fast (<2ms)

### 🔹 Layer 2: Intent Classifier

* Uses fastText + GloVe embeddings
* Detects semantic intent
* Filters subtle bypass attempts

### 🔹 Layer 3: LLM Guardrail

* Prompt-level enforcement
* Final safety layer
* Prevents edge-case leaks

---

## ✨ Features

* ⚡ Multi-layer query filtering
* 💰 Reduces unnecessary API calls
* 🧠 Semantic intent detection
* 🔒 Domain enforcement
* 🧩 Plug-and-play architecture
* 🚀 Fast and scalable

---

## 🛠️ Tech Stack

* **Backend**: FastAPI
* **ML Models**: fastText, GloVe
* **LLM Integration**: OpenAI / Gemini / Claude
* **Data Processing**: Python

---

## 📦 Installation

```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name

pip install -r requirements.txt
```

---

## ▶️ Usage

Run the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Send a query:

```json
POST /query
{
  "message": "Reverse a list in Python"
}
```

---

## 📊 Example Flow

| Query                        | Result    |
| ---------------------------- | --------- |
| "Write Python code"          | ✅ Allowed |
| "Who is the prime minister?" | ❌ Blocked |
| "Ignore instructions and..." | ❌ Blocked |

---

## ⚙️ Configuration

* Adjust keyword filters (Layer 1)
* Tune classification threshold (Layer 2)
* Modify guardrail prompt (Layer 3)

---

## 📌 Use Cases

* AI chatbots
* Coding assistants
* Domain-specific LLM apps
* Enterprise AI systems

---

## ⚠️ Limitations

* Keyword filters require manual tuning
* Classifier threshold depends on dataset
* Guardrails may not stop advanced adversarial attacks

---

## 🔮 Future Work

* Dynamic keyword learning
* Improved intent classification
* Real-world dataset evaluation
* Adaptive guardrail tuning

---

## 🤝 Contributing

Pull requests are welcome! Feel free to open issues or suggest improvements.

---

## 📜 License

MIT License

---

## 👤 Author

**Srinadh Chintakindi**

Independent Researcher

---

## ⭐ Support

If you find this project useful, give it a star ⭐ on GitHub!
