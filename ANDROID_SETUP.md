# 📱 Android Redis Server Setup (Termux)

This guide sets up your **Android phone** as a lightweight **Redis database server** using **Termux**.  
The Redis server stores text embeddings used by your **HR Chatbot** running on a laptop.

---

## ⚙️ Requirements
- Android device (Android 8.0 or higher)
- Wi-Fi connection (same network as laptop)
- [Termux](https://termux.com/) installed
- Optional: [Termux:API](https://f-droid.org/en/packages/com.termux.api/) or [Termux:Boot](https://f-droid.org/en/packages/com.termux.boot/) for automation

---

## 🪜 Step-by-Step Setup (All Commands)

> 🧠 Copy and paste the following commands **one block at a time** into your Termux terminal.

```bash
# -----------------------------------------
# 1️⃣ UPDATE PACKAGES
# -----------------------------------------
pkg update && pkg upgrade -y

# -----------------------------------------
# 2️⃣ INSTALL REDIS
# -----------------------------------------
pkg install redis -y

# -----------------------------------------
# 3️⃣ (OPTIONAL) INSTALL SSH FOR REMOTE ACCESS
# -----------------------------------------
pkg install openssh -y

# -----------------------------------------
# 4️⃣ START REDIS SERVER
# -----------------------------------------
# Run Redis with authentication
redis-server --port 6379 --requirepass myStrongRedisPassword123
# ⚠️ Keep this Termux session running while Redis is active.
# Closing Termux will stop the server.

# -----------------------------------------
# 5️⃣ VERIFY REDIS INSTALLATION
# -----------------------------------------
# Open a new Termux session (swipe or long-press and select "New session")
redis-cli -a myStrongRedisPassword123 ping
# ✅ Expected output: PONG

# -----------------------------------------
# 6️⃣ CHECK AND NOTE YOUR ANDROID IP ADDRESS
# -----------------------------------------
ip addr show wlan0
# Look for something like: inet 192.168.1.105/24
# → Here 192.168.1.105 is your phone’s IP address

# -----------------------------------------
# 7️⃣ (OPTIONAL) ENABLE SSH FOR SECURE ACCESS
# -----------------------------------------
sshd
# From your laptop, connect securely:
# ssh -L 6379:localhost:6379 user@<android_ip>

# -----------------------------------------
# 8️⃣ TEST REDIS CONNECTION FROM LAPTOP
# -----------------------------------------
# Run this command on your LAPTOP terminal (replace <android_ip> with your actual phone IP)
redis-cli -h <android_ip> -p 6379 -a myStrongRedisPassword123 ping
# ✅ Expected output: PONG
