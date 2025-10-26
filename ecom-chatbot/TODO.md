# TODO: E-commerce Website Implementation

## Backend Minor Tweaks
- [x] Stop duplicate uvicorn process to avoid conflicts.
- [x] Add root endpoint in backend/main.py to serve frontend/index.html at /.
- [x] Read and verify backend/crud.py for all required functions (e.g., create_order, get_order, etc.); implement any missing ones.
- [x] Seed DB with sample products (e.g., via a temporary endpoint or script using /products POST).

## Frontend Implementation
- [x] Update frontend/index.html: Add structure for auth modals, product grid, cart sidebar, orders table, chat widget.
- [x] Update frontend/style.css: Implement responsive e-commerce styling (grids, forms, buttons).
- [x] Update frontend/app.js: Add auth handling (login/register, JWT storage), API calls (fetch products/cart/orders/chat), DOM updates, RAG chat integration.

## RAG Enhancements
- [x] Ingest sample product descriptions into KBDocument for similarity search (using /ingest or ingest.py).

## Testing and Followup
- [ ] Restart uvicorn server after changes.
- [ ] Test full flow: Auth, browse/add products, cart/checkout, view orders, RAG chat for recommendations (use browser_action).
- [ ] Handle any errors (e.g., stock checks, validation).