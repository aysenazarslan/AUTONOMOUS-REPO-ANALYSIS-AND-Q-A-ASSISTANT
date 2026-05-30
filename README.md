#  Autonomous Repo Analysis and Q&A Assistant

An advanced, autonomous multi-agent system powered by DeepSeek that dynamically clones, parses, and analyzes GitHub repositories to provide highly accurate, context-aware answers to user queries.

## ✨ Key Features
* **AST-Based RAG Engine:** Parses Python source code into semantic architectural blocks (functions, classes) rather than traditional fixed-size text chunks, preserving code integrity.
* **Multi-Agent Orchestration:** Utilizes a ReAct-based architecture with specialized agents (Coordinator, Architecture, Security) for targeted code analysis.
* **DeepSeek LLM Integration:** Leverages cutting-edge reasoning models to achieve high accuracy in "LLM-as-a-Judge" benchmarks.
* **Autonomous Execution:** Seamlessly downloads public/private repositories, indexes them into a local ChromaDB vector database, and generates comprehensive technical audit reports.

## 🛠️ Tech Stack
* **Language:** Python
* **LLM:** DeepSeek
* **Vector DB:** ChromaDB
* **UI:** Streamlit
* **Architecture:** Multi-Agent System (ReAct)

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone [https://github.com/kullaniciadin/senin-repon.git](https://github.com/kullaniciadin/senin-repon.git)
cd senin-repon
2. Set up the virtual environment
Bash
python -m venv venv
# For Windows:
.\venv\Scripts\activate
# For Mac/Linux:
source venv/bin/activate
3. Install dependencies
Bash
pip install -r requirements.txt
4. Configure Environment Variables
Create a .env file in the root directory and add your API key:

Kod snippet'i
DEEPSEEK_API_KEY=your_deepseek_api_key_here
5. Run the Application
Bash
streamlit run app.py

---

### 🚀 Aşama 3: GitHub'a Fırlatma (Push)

Her şey hazır! Şimdi kodları bulutla buluşturma vakti.

**1. Gereksinim Listesini Oluştur:**
Terminalde kodunu çalıştıracak kütüphaneleri dışa aktar:
```bash
pip freeze > requirements.txt