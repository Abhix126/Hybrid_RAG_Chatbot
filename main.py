import redis
from sentence_transformers import SentenceTransformer
import numpy as np
import ollama
import os

# -----------------------------
# CONFIGURATION
# -----------------------------
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_PASSWORD = "myStrongRedisPassword123"
RULES_FILE = "rules.txt"
EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"
SIMILARITY_THRESHOLD = 0.29145  # Lower threshold for looser matching

# -----------------------------
# CONNECT TO REDIS
# -----------------------------
try:
    r = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        password=REDIS_PASSWORD,
        decode_responses=False
    )
    r.ping()
    print("✅ Connected to Redis!")
except redis.AuthenticationError:
    print("❌ Redis authentication failed!")
    exit(1)
except Exception as e:
    print(f"❌ Redis connection failed: {e}")
    exit(1)

# -----------------------------
# LOAD EMBEDDING MODEL
# -----------------------------
print("📥 Loading embedding model...")
model = SentenceTransformer(EMBEDDING_MODEL)
embedding_dim = model.get_sentence_embedding_dimension()
print(f"✅ Embedding model loaded! Dimension: {embedding_dim}")

# -----------------------------
# LOAD RULES
# -----------------------------
def load_rules():
    rules = []
    if not os.path.exists(RULES_FILE):
        print(f"❌ {RULES_FILE} not found.")
        exit(1)
    with open(RULES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() and ":" in line:
                number, text = line.split(":", 1)
                rules.append({"number": number.strip(), "text": text.strip()})
    return rules

rules = load_rules()

# -----------------------------
# CLEAR OLD EMBEDDINGS
# -----------------------------
for key in r.keys("rule:*:embedding"):
    r.delete(key)
print("♻️ Cleared old embeddings from Redis.")

# -----------------------------
# STORE EMBEDDINGS IN REDIS
# -----------------------------
print("📥 Loading rules into Redis...")
for rule in rules:
    text = rule["text"]
    emb = model.encode(text, normalize_embeddings=True)  # normalized embeddings
    emb_key = f"rule:{rule['number']}:embedding"
    r.set(emb_key, np.array(emb, dtype=np.float32).tobytes())
    r.set(f"rule:{rule['number']}:text", text.encode("utf-8"))
print("✅ Rules loaded successfully!")

# -----------------------------
# RETRIEVE EMBEDDINGS
# -----------------------------
def get_rule_embeddings():
    data = []
    for rule in rules:
        emb_bytes = r.get(f"rule:{rule['number']}:embedding")
        if emb_bytes:
            emb = np.frombuffer(emb_bytes, dtype=np.float32)
            data.append((rule["number"], rule["text"], emb))
    return data

rule_embeddings = get_rule_embeddings()

# -----------------------------
# COSINE SIMILARITY
# -----------------------------
def cosine_similarity(a, b):
    # a and b are already normalized
    return np.dot(a, b)

# -----------------------------
# FIND BEST RULE
# -----------------------------
def find_best_rule(user_input):
    query_emb = model.encode(user_input, normalize_embeddings=True)
    best_sim = -1
    best_rule = None

    for number, text, emb in rule_embeddings:
        sim = cosine_similarity(query_emb, emb)
        if sim > best_sim:
            best_sim = sim
            best_rule = (number, text)

    if best_sim >= SIMILARITY_THRESHOLD:
        return best_rule
    return None

# -----------------------------
# GENERAL PROMPT HANDLER
# -----------------------------
def handle_general_prompts(user_input):
    msg = user_input.lower()
    general_responses = {
        "hi": "Hello! How can I help you with company policies today?",
        "hello": "Hi there! Need help understanding any company rules?",
        "hey": "Hey! How can I assist you with company policies?",
        "bye": "👋 Goodbye!",
        "exit": "👋 Goodbye!",
        "quit": "👋 Goodbye!",
        "thanks": "You're welcome! 😊",
        "thank you": "You're welcome! 😊",
        "yes": "Got it! Could you please clarify what you mean?",
        "no": "No problem! Let me know if you have other questions."
    }
    return general_responses.get(msg, None)

# -----------------------------
# GENERATE RESPONSE WITH OLLAMA
# -----------------------------
def generate_response_with_ollama(user_input, rule_text, rule_number):
    prompt = f"""
You are a helpful HR assistant that explains company rules conversationally.
A user asked: "{user_input}"
Relevant rule: "{rule_text}" (Reference: {rule_number})
Explain this rule clearly and politely, as if talking to a colleague.
Keep your response short and friendly.
"""
    response = ollama.chat(model="llama3.2:3b", messages=[{"role": "user", "content": prompt}])
    return response["message"]["content"].replace("\n\n", " ").replace("\n", " ").strip()

# -----------------------------
# MAIN CHAT LOOP
# -----------------------------
print("💬 CLI Chatbot is ready! Type 'exit' to quit.")
while True:
    user_input = input("You: ").strip()
    if not user_input:
        continue

    # 1️⃣ Handle general prompts
    general_reply = handle_general_prompts(user_input)
    if general_reply:
        print(f"Bot: {general_reply}")
        if user_input.lower() in ["bye", "exit", "quit"]:
            break
        continue

    # 2️⃣ Handle rule-based queries
    best_rule = find_best_rule(user_input)
    if best_rule:
        number, text = best_rule
        bot_reply = generate_response_with_ollama(user_input, text, number)
        print(f"Bot: {bot_reply}")
    else:
        print("Bot: Hmm, I’m not sure about that. Can you clarify? 🤔")
