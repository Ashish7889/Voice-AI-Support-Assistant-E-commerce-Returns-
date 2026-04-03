# 🎙️ Voice AI Support Assistant (Jarvis Edition)

A professional, ultra-low latency Voice AI Assistant for e-commerce support. Grounded in real data, it handles order tracking, returns, and policies with "Jarvis-style" streaming performance.

---

## 🚀 Quick Start in 3 Steps

### 1. Set Up Environment
Install the dependencies and add your Gemini API Key.
```bash
pip install -r requirements.txt
```
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 2. Run the Jarvis CLI (Recommended)
Experience ultra-fast, real-time voice interaction:
```bash
python main.py --mic --user_id U1 --jarvis
```
*Wait for `[LISTENING]`, then ask "Where is my order?" or "What is the return policy?"*

### 3. Run the API Server
Start the backend for web or mobile integration:
```bash
python app.py
```
*API docs available at: http://localhost:8000/docs*

---

## 📸 Visual Demo (Jarvis in Action)

| **Query: Order Status** | **Query: Returns & Policies** |
|:---:|:---:|
| ![Order Status](screenshots/demo1.jpg) | ![Returns](screenshots/demo2.png) |
| **Query: Refund Process** | **Live VAD & Peak Detection** |
| ![Refund Policy](screenshots/demo3.jpg) | ![VAD Debug](screenshots/demo4.jpg) |

---

## 🛠 Features
- **Jarvis Mode**: Real-time streaming (LLM starts speaking before it finishes thinking).
- **Grounded AI**: Strictly uses `orders.json` and `policies.json` to prevent hallucinations.
- **Voice Activity Detection (VAD)**: Automatically detects when you start and stop speaking.
- **High-Quality TTS**: Uses premium Edge-TTS for Natural English responses.

## 📁 Project Structure
- `data/`: JSON datasets for orders and policies.
- `src/`: Core logic for STT, TTS, LLM, and the Jarvis Orchestrator.
- `main.py`: Interactive CLI entry point.
- `app.py`: FastAPI backend.

---

## 💡 Pro Tips
- Use `--user_id U1` or `U2` to test different order histories.
- Use `--audio query.wav` to process a pre-recorded file instead of the mic.
- In **Jarvis Mode**, the text transcript is shown live as the AI speaks.
