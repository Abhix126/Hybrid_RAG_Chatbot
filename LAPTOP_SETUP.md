# 💻 Laptop Setup — HR Policy Chatbot

This guide explains how to set up your **laptop environment** to run the **HR Policy Chatbot**,  
which connects to a **Redis database server** hosted on your Android phone.

---

## 🧩 Overview

The laptop performs all **AI-related computation**, including:
- Loading and encoding company policies using **Sentence Transformers**.
- Running the **Ollama LLM** (e.g., LLaMA 3.2:3B) for natural responses.
- Searching for similar policies using **semantic embeddings**.
- Communicating with the **Redis server** on your Android device.

---

## ⚙️ Requirements

- **Operating System:** Windows / Linux / macOS  
- **Python:** Version **3.12 or higher**  
- **Redis Server:** Running on your Android device (see `Android Setup`)  
- **Ollama:** Installed and configured on your laptop  
  (Download from: [https://ollama.com/download](https://ollama.com/download))

---

## 🪜 Step-by-Step Setup (All Commands)

> 🧠 Copy and paste each block into your **laptop terminal or command prompt**.

```bash
# -----------------------------------------
# 1️⃣ CHECK PYTHON VERSION
# -----------------------------------------
python --version
# ✅ Expected: Python 3.12.x or higher

# -----------------------------------------
# 2️⃣ CREATE A NEW VIRTUAL ENVIRONMENT (RECOMMENDED)
# -----------------------------------------
python -m venv chatbot_env
# Activate it:
# On Windows:
chatbot_env\Scripts\activate
# On Linux/macOS:
source chatbot_env/bin/activate

# -----------------------------------------
# 3️⃣ INSTALL REQUIRED PYTHON PACKAGES
# -----------------------------------------
pip install --upgrade pip
pip install redis sentence-transformers ollama numpy

# -----------------------------------------
# 4️⃣ CLONE OR PREPARE YOUR PROJECT FOLDER
# -----------------------------------------
# Ensure you have these files in your chatbot project folder:
#   - main.py            → chatbot script
#   - rules.txt          → HR policy rules file
#   - README_Laptop.md   → this setup guide
# Example folder structure:
#   chatbot_project/
#     ├── main.py
#     ├── rules.txt
#     └── README_Laptop.md

# -----------------------------------------
# 5️⃣ CONFIGURE REDIS CONNECTION IN main.py
# -----------------------------------------
# Open main.py and set the following parameters to match your Android Redis server:
# Example:
# REDIS_HOST = "192.168.1.105"            # Replace with your phone’s IP
# REDIS_PORT = 6379
# REDIS_PASSWORD = "myStrongRedisPassword123"
# RULES_FILE = "rules.txt"
# EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"

# -----------------------------------------
# 6️⃣ VERIFY REDIS CONNECTION (OPTIONAL)
# -----------------------------------------
# You can test the connection using the Redis CLI:
redis-cli -h 192.168.1.105 -p 6379 -a myStrongRedisPassword123 ping
# ✅ Expected output: PONG

# -----------------------------------------
# 7️⃣ START THE CHATBOT
# -----------------------------------------
python main.py
# You should see:
# "Connected to Redis!"
# "Loading embedding model..."
# "CLI Chatbot is ready! Type 'exit' to quit."

# -----------------------------------------
# 8️⃣ INTERACT WITH THE CHATBOT
# -----------------------------------------
# Example interaction:
# You: What is the leave policy?
# Bot: Employees can take up to 12 casual leaves per year to maintain work-life balance.
