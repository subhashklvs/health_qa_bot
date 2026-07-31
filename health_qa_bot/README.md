# 🩺 Health QA Bot

An AI-powered, secure health information assistant utilizing state-of-the-art Natural Language Processing (NLP). This application features a premium dark-themed web interface built in Streamlit, integrates an SQLite backend for user authentication and persistent chat sessions, retrieves real-time medical information using DuckDuckGo search (acting as a web-based Retrieval-Augmented Generation / RAG system), and answers queries using Groq's high-performance `llama-3.3-70b-versatile` model.

---

## 🌟 Features

- **Secure User Authentication:** Form-based registration and login system with user credentials stored securely in SQLite. Passwords are encrypted using high-security salt-hashing with `bcrypt`.
- **Search-Augmented Generation (Web-RAG):** Automatically queries the web for the latest medical/health context to augment the model prompt, minimizing AI hallucinations.
- **State-of-the-Art LLM Integration:** Powered by the best-in-class open LLM on Groq: **Llama 3.3 (70B Versatile)**, optimized for accurate, fast responses.
- **Account & Profile Settings:** An interactive sidebar settings drawer to manage your personal profile:
  - **Change Password:** Securely update passwords after current hash verification.
  - **Delete Account:** Instantly delete your profile and all associated chat logs from the system database.
- **Persistent Personal Sessions:** Chat history and past questions are securely tied to your personal account. Your history is loaded automatically when you sign in and persists across devices until you click "Clear Chat".
- **Response Control:** Adjust response temperature using an interactive slider to control precision versus creativity.
- **Smart Chat History:** Keep track of recent questions in the sidebar. Click on any past question to quick-fill the chat input.
- **Premium Custom UI:** Styled with a modern dark mode gradient interface, custom glassmorphic cards, and responsive input styling.
- **Medical Disclaimer:** A prominent built-in disclaimer reminding users that the assistant provides general health information and is not a substitute for professional medical advice.

---

## 🛠️ Tech Stack

- **Frontend/App Framework:** [Streamlit](https://streamlit.io/)
- **LLM Inference:** [Groq Cloud API](https://wow.groq.com/)
- **Database Backend:** SQLite3 (Local file-based database `health_users.db`)
- **Encryption/Hashing:** [bcrypt](https://pypi.org/project/bcrypt/)
- **Search Engine API:** [DuckDuckGo Search](https://pypi.org/project/duckduckgo-search/)
- **Environment Management:** [python-dotenv](https://pypi.org/project/python-dotenv/)

---

## 📋 Prerequisites

Before running the application, make sure you have:
1. Python 3.9 or higher installed.
2. A **Groq API Key** (Obtain one from the [Groq Console](https://console.groq.com/)).

---

## 🚀 Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone <repository-url>
   cd health_qa_bot
   ```

2. **Install Dependencies:**
   Install all required packages from `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

---

## 🏃 Running the Application

Start the Streamlit development server by running:
```bash
streamlit run app.py
```

Once started, the application will be accessible in your web browser at `http://localhost:8501`.

---

## 📁 Project Structure

```
health_qa_bot/
│
├── .streamlit/
│   └── config.toml          # Streamlit theme & UI configurations
│
├── app.py                   # Main application code (UI, RAG, & API Integration)
├── auth.py                  # User management backend (SQLite connection, bcrypt hashing)
├── health_users.db          # SQLite database storing users and chat histories (created on load)
├── requirements.txt         # Python project dependencies
├── .env                     # Local environment variables (API keys)
└── README.md                # Project documentation
```

---

## ⚠️ Medical Disclaimer

This bot is designed to provide general health information and educational content only. It **does not** provide medical diagnoses, treatment recommendations, or professional advice. Always consult a qualified healthcare professional or doctor for any health concerns or before making medical decisions.




