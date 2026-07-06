# aflow-core 🚀

An asynchronous, event-driven orchestration engine built with FastAPI and OpenAI. This repository serves as a production-grade blueprint for managing real-time voice payloads and asynchronous messaging loops.

## 🛠️ Architecture Highlights

- **Dynamic Voice Configuration:** Intercepts real-time phone calls via Vapi, parses session context, and updates agent criteria mid-stream.
- **Asynchronous Message Routing:** Processes incoming WhatsApp payloads non-blocking via Pydantic schema validation.
- **Background Tasks Optimization:** Offloads heavy downstream execution (like transaction handling or SMTP alerts) to FastAPI's background threadpool to maintain latency under 200ms.

## ⚙️ Local Setup

