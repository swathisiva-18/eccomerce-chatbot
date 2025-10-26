# eccomerce-chatbot
This is a full-stack e-commerce application integrated with a Retrieval-Augmented Generation (RAG) chatbot for customer support. The app allows users to browse products, manage carts, place orders, and interact with an AI chatbot that provides personalized recommendations and support using local embeddings and LLMs.


# E-commerce Application with RAG Chatbot

## Overview

This is a full-stack e-commerce application integrated with a Retrieval-Augmented Generation (RAG) chatbot for customer support. The app allows users to browse products, manage carts, place orders, and interact with an AI chatbot that provides personalized recommendations and support using local embeddings and LLMs.

### Key Technologies
- **Backend**: FastAPI (API framework), SQLAlchemy (ORM), SQLite (local database)
- **Embeddings**: sentence-transformers (for vector embeddings of product/docs)
- **LLM**: Ollama (local inference, e.g., llama3 model)
- **Frontend**: Simple HTML, CSS, JavaScript (single-page app with navigation)
- **Other**: FAISS (vector search), Loguru (logging), JWT (authentication)

### Features
- **User Authentication**: Register, login, logout with JWT tokens
- **Product Management**: Browse products (seeded with samples: laptops, phones, clothing, books)
- **Cart & Checkout**: Add/remove items, view cart, checkout to create orders and payments
- **Orders**: View order history and details
- **RAG Chatbot**: AI support chat that retrieves relevant product/docs for context-aware responses (e.g., "recommend a laptop")
- **Admin/Seed**: Endpoint to seed sample products and RAG documents
- **Local Setup**: No external services required (SQLite + local Ollama)

## Prerequisites
- Python 3.8 or higher (download from https://www.python.org/)
- Ollama installed (download from https://ollama.com)
  - Pull a model: `ollama pull llama3` (or similar)
  - Start Ollama: `ollama serve`
- Git (optional, for cloning, download from https://git-scm.com/)

## Setup Instructions

### Step 1: Clone or Download the Project
- Open a terminal or command prompt.
- Navigate to your desired directory (e.g., Desktop).
- Run: `git clone <repo-url>` (replace <repo-url> with the actual repository URL).
- Alternatively, download the ZIP from the repository and extract it.
- Change to the project directory: `cd ecom-chatbot` (adjust if the folder name differs).

### Step 2: Install Dependencies
- Create a virtual environment (recommended to avoid conflicts):
  - Run: `python -m venv venv`
  - Activate it:
    - On Windows: `venv\Scripts\activate`
    - On macOS/Linux: `source venv/bin/activate`
- Install required packages: `pip install -r requirements.txt`
- If you encounter errors, ensure pip is up to date: `pip install --upgrade pip`

### Step 3: Configure Environment (Optional but Recommended)
- Create a `.env` file in the root directory (same level as README.md).
- Add the following content (customize as needed):
  ```
  SECRET_KEY=your-secret-key-here  # Generate a strong random key for JWT
  OOLAMA_URL=http://localhost:11434  # Default Ollama endpoint
  DEFAULT_MODEL=llama3  # Or your preferred model (e.g., mistral)
  DATABASE_URL=sqlite:///./chatbot.db  # Default SQLite path
  ```
- If not set, the app uses defaults.

### Step 4: Set Up Ollama (For Full RAG Functionality)
- Download and install Ollama from https://ollama.com.
- Open a new terminal and run: `ollama pull llama3` (this downloads the llama3 model; it may take time).
- Start Ollama: `ollama serve` (keep this running in the background).
- Verify: Open another terminal and run `ollama list` to see available models.

### Step 5: Seed Sample Data
- The database (SQLite: `chatbot.db`) is created automatically on first run.
- Start the server first (see Step 6).
- Seed products and RAG docs:
  - Open a browser and visit: http://localhost:8000/seed
  - Or use curl: `curl -X POST http://localhost:8000/seed`
- This adds 5 sample products (laptop, smartphone, t-shirt, jeans, book) and 5 knowledge base documents for RAG.

### Step 6: Run the Application
- Ensure the virtual environment is activated (from Step 2).
- Run: `uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload`
- The server will start and show logs. It should say "Application startup complete."
- Access the app:
  - Frontend: http://localhost:8000
  - API Documentation: http://localhost:8000/docs (Swagger UI for testing endpoints)

## Usage

### Frontend
- **Navigation**: Use the top nav bar (Home, Products, Cart, Orders, Login/Register, Logout, Chat Support).
- **Home**: Welcome page with call-to-action buttons.
- **Products**: Browse and add items to cart (login required for cart actions).
- **Cart**: View items, adjust quantities, remove items, checkout.
- **Orders**: View order history and details (login required).
- **Auth**: Register a new account or login to access restricted features.
- **Chat**: Switch to Chat Support, type messages (e.g., "Recommend electronics" or mention an order ID for context).
- **Logout**: Clears token and redirects to home.

### API Endpoints (via /docs or curl)
- **Auth**:
  - POST /register: Create user `{ "name": "John", "email": "john@example.com", "password": "pass123" }`
  - POST /token: Login `{ "username": "email", "password": "pass" }` (returns JWT token)
- **Products**:
  - GET /products: List all products
  - GET /products/{id}: Get product details
  - POST /products: Create product (admin, requires auth)
- **Cart** (requires auth token in Authorization: Bearer <token>):
  - POST /cart/add: `{ "product_id": 1, "quantity": 1 }`
  - GET /cart: View cart items
  - DELETE /cart/remove/{product_id}: Remove item
- **Orders/Checkout** (requires auth):
  - POST /checkout: `{ "items": [...], "payment_method": "credit" }` (from cart)
  - GET /orders: List user orders
  - GET /orders/{order_id}: Order details
- **Chat/RAG** (no auth required):
  - POST /chat: `{ "message": "Help with laptop", "order_id": "ORD-123" (optional) }`
- **Other**:
  - POST /seed: Seed sample data
  - POST /ingest: Add KB document for RAG
  - POST /ticket: Create support ticket (requires auth)
  - GET /health: Server status

### Example Workflow
1. Register/Login via frontend or API.
2. Browse products, add to cart.
3. Checkout to place order.
4. Chat: "What about the laptop I ordered?" (uses order context + RAG).
5. View orders.

## Project Structure
```
ecom-chatbot/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── TODO.md                # Development tasks
├── .env                   # Environment variables (optional)
├── backend/               # FastAPI backend
│   ├── __init__.py
│   ├── main.py            # App entrypoint, routes
│   ├── models.py          # SQLAlchemy models (User, Product, Cart, Order, etc.)
│   ├── schemas.py         # Pydantic schemas for API
│   ├── crud.py            # Database operations
│   ├── database.py        # SQLite setup
│   ├── rag.py             # RAG retrieval (FAISS similarity search)
│   ├── ingest.py          # Document ingestion + embedding
│   ├── oolama_client.py   # Ollama API calls
│   └── utils.py           # Helpers
├── frontend/              # Static frontend files
│   ├── index.html         # Main page with navigation/pages
│   ├── app.js             # JS logic (auth, API calls, UI interactions)
│   └── style.css          # Styles
├── embeddings/            # Cached embedding models
│   ├── __init__.py
│   └── model_cache/       # Downloaded models
├── backend/logs/          # Logs (app.log)
└── chatbot.db             # SQLite database (auto-created)
```

## Testing
- **Backend**: Use /docs for interactive API testing. Curl examples above.
- **Frontend**: Open http://localhost:8000, test navigation/auth/cart/chat.
- **RAG Chat**: Ensure Ollama is running; test with product-related queries.
- **Edge Cases**: Try invalid login, empty cart checkout, non-existent order in chat.

## Troubleshooting
- **Database Errors**: Delete `chatbot.db` and restart server to recreate tables.
- **Ollama Issues**: Verify `ollama list` shows models; check OOLAMA_URL in .env.
- **Port Conflicts**: Change port in uvicorn command (e.g., --port 8001).
- **Embeddings Slow**: First run downloads models to embeddings/model_cache.
- **Static Files 404**: Ensure app.mount("/static", StaticFiles(directory="frontend")) in main.py.
- **Auth Errors**: Use correct token format in headers.
- **Server Won't Start**: Check Python version, dependencies, and virtual env activation.
- **Chat Not Working**: Ensure Ollama is running and model is pulled.

## Development
- Add features: Payment integration, image uploads, advanced search.
- Extend RAG: More docs, hybrid search.
- Deploy: Use Docker for containerization; migrate to PostgreSQL for production.

## License
MIT License - feel free to use and modify.

