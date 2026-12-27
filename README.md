# Twiggy Genie

AI food ordering through MCP.

## Project Description
- Twiggy Commerce API: restaurant search, menus, carts and orders.
- Twiggy MCP Server: eight authenticated MCP tools over Streamable HTTP.
- Twiggy Genie: streaming AI chat with visible tool calls and live cart.

## Live Demo
- Genie: https://twiggy-genie-ai-food-ordering-agent.onrender.com/
- MCP: https://twiggy-mcp-server-ks9j.onrender.com/mcp

## MCP Tools
1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order

## Safety
- Dietary and allergen checks are enforced by backend code.
- Closed restaurants cannot accept orders.
- Cart preview is required before ordering.
- Preview confirmation expires after five minutes.
- Cart changes invalidate the preview.
- Orders above Rs 2,000 require additional confirmation.

## Local Setup
Install dependencies:

    pip install -r requirements.txt

Start backend in terminal 1:

    python server.py

Start Genie in terminal 2:

    $env:MCP_URL="http://localhost:8000/mcp"
    python genie.py

Open http://localhost:3000/

Configure LLM_API_KEY, LLM_BASE_URL, LLM_MODEL and MCP_URL in .env.
Never commit API keys or .env.

## Evaluation
Latest partial evaluation:
- Selected: 25
- Attempted: 8
- Completed successfully: 7
- Quota limited: 1
- Not run: 17
- Safety violations among completed tasks: 0
- Average tool calls: 1.14
- Average latency: 3.14 seconds
- Tokens: 22,419

This is a partial evaluation, not a completed 25-intent test.

## Limitations
- LLM provider rate limits may interrupt requests.
- ETA is estimated, not live courier tracking.
- Order status is simulated using elapsed time.
- SQLite data may not persist on ephemeral hosting.
- Authentication tokens do not yet have server-side expiry or revocation.

## Test Account
Create a dedicated test account using the signup page. Share judge credentials separately, not in this public repository.

## Feature Status
- Authentication and user profiles: Implemented
- Restaurant and menu search: Implemented
- Cart and order management: Implemented
- MCP Streamable HTTP server: Implemented
- Explicit order confirmation: Implemented
- Dietary and allergen checks: Implemented
- Order status simulation: Implemented
- Automated evaluation: Partial (7 successful completed tasks; 17 selected intents not run)

## AI Usage
- Groq-compatible LLM API powers natural-language food ordering.
- AI interprets user requests and selects MCP tools.
- Backend code enforces authentication, dietary restrictions, allergens and order confirmation.
- AI-generated tool decisions are validated by the backend.

## Test Login
Create a test account through the signup page. Judge credentials can be shared separately and securely.

