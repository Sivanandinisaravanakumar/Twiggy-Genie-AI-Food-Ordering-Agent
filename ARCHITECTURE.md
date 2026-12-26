# Twiggy Genie - System Architecture

## 1. Overview

Twiggy Genie is an AI-powered conversational food ordering system built using a Python-based AI agent and a Model Context Protocol (MCP) commerce server.

The architecture separates conversational intelligence from critical commerce operations. The AI agent understands user requests and selects tools, while the backend validates dietary restrictions, cart operations, and order confirmations.

## 2. High-Level Architecture

```text
                  USER
                    |
                    v
          +---------------------+
          |   Genie Web UI      |
          | HTML / CSS / JS     |
          +---------------------+
                    |
                    | HTTP / SSE streaming
                    v
          +---------------------+
          |    Genie Agent      |
          |    genie.py         |
          |                     |
          | LLM Integration     |
          | Conversation Logic  |
          | MCP Client          |
          +---------------------+
                    |
                    | Streamable HTTP
                    | Bearer Authentication
                    v
          +---------------------+
          |    MCP Server       |
          |    server.py        |
          |                     |
          | Authentication      |
          | Safety Validation   |
          | Commerce Tools      |
          +---------------------+
                    |
             +------+------+
             |             |
             v             v
      +-------------+ +-------------+
      | JSON Dataset| | SQLite DB   |
      | Restaurants | | Users       |
      | Dishes      | | Carts       |
      | Intents     | | Orders      |
      +-------------+ +-------------+3. Main Components
3.1 Frontend - Genie Web Interface
File: new_page.html

The frontend provides:
- Conversational chat interface.
- User message input.
- Email/password signup and login.
- User profile setup and retrieval.
- Streaming chat responses.
- Visible MCP tool activity.
- Live cart display.
- Order response presentation.
The frontend communicates with the Genie application through HTTP endpoints and receives streamed chat responses.
3.2 AI Agent - Genie
File: genie.py

The Genie agent is responsible for:
- Understanding natural-language requests.
- Maintaining conversation history.
- Communicating with the configured LLM provider.
- Connecting to the MCP server using a Streamable HTTP MCP client.
- Discovering available MCP tools.
- Selecting and executing relevant tools.
- Processing tool results.
- Streaming user-friendly responses.
- Managing order confirmation state.
The application uses server-sent events (SSE) to stream chat responses to the frontend.
3.3 MCP Commerce Server
File: server.py

The MCP server exposes eight commerce operations through Streamable HTTP.

It handles:
- Bearer-token authentication.
- User profile retrieval.
- Dietary and allergen validation.
- Restaurant and dish searches.
- Cart operations.
- Order previews.
- Order placement.
- Order tracking and cancellation.
3.4 Data and Storage
JSON datasets
- restaurants.json: Restaurant information.
- dishes.json: Dish details, prices, dietary information, and other attributes.
- intents.json: Sample evaluation intents.
SQLite database

The local database stores user profiles, shopping carts, and order-related information.
4. MCP Tool Execution Flow
The system exposes eight typed MCP tools:
1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order
The AI agent selects tools based on the user's request and uses actual IDs returned by previous tool calls. Each authenticated request is associated with the user's bearer token.
5. Order Placement Workflow
User requests food
        |
        v
Search matching restaurants and dishes
        |
        v
Retrieve restaurant menu
        |
        v
User selects a dish
        |
        v
Add dish to cart
        |
        v
Preview order
        |
        v
Display items and total
        |
        v
Ask for explicit confirmation
        |
        v
User confirms
        |
        v
Validate confirmation ID
        |
        v
Revalidate cart and restaurant
        |
        v
Place order
        |
        v
Return order details


Order placement is separated from cart management. A preview generates a confirmation ID that expires after five minutes. The ID is single-use, and the cart is revalidated before order placement.

Orders above Rs. 2,000 require an additional explicit confirmation.
6. Safety Architecture
Safety-critical checks are implemented in the backend.
Dietary Restrictions
The backend checks the user's dietary profile and filters or validates dishes according to applicable restrictions.
Allergen Protection
Dish allergen information is checked against the user's declared allergens during relevant commerce operations.
Transaction Safety
- An order preview is required before placement.
- A valid confirmation ID is required.
- Confirmation IDs expire after five minutes.
- Confirmation IDs cannot be reused.
- Cart contents are revalidated before order placement.
- Orders above Rs. 2,000 require two explicit user confirmations. The second confirmation invokes the MCP placement tool directly, without another LLM call.
- Closed restaurants cannot proceed through checkout.
Untrusted Data
Restaurant descriptions are excluded from model-facing search results to reduce exposure to potentially malicious instructions embedded in external content.
7. Authentication Flow
1. The user signs up with an email and password or logs in with existing credentials.
2. The Genie application forwards the request to the MCP server.
3. The MCP server generates a bearer token.
4. The token is associated with a user profile in SQLite.
5. The frontend stores the token in browser local storage.
6. Genie sends the token in the Authorization header when connecting to the MCP server.
7. The MCP server validates the token before processing authenticated operations.
The application supports email/password registration and login. Passwords are stored as salted PBKDF2 hashes; bearer tokens identify authenticated sessions.
8. Evaluation Architecture
File: evals.py

The evaluation script is configured to run up to 25 sample intents from the supplied evaluation dataset.

It records:
- Task completion.
- Dietary and allergen violations.
- Budget violations.
- Unconfirmed order placement.
- Tool usage.
- Execution time.
- Token consumption.
- Estimated cost when configured.
Evaluation results are written to eval_results.json.

Actual evaluation performance must be determined from a completed run. Incomplete or rate-limited runs should not be treated as successful evaluations.
9. Technology Stack
Layer    Technology
Frontend    HTML, CSS, JavaScript
Agent    Python
LLM Integration    OpenAI-compatible API
LLM Provider    Groq
MCP    Model Context Protocol
Transport    Streamable HTTP
Chat Streaming    Server-Sent Events
Backend    Starlette
Validation    Pydantic
HTTP Client    HTTPX
Database    SQLite
Dataset    JSON
10. Current Architecture Limitations
- Session tokens currently have no expiry or logout-time server-side revocation.
- Delivery ETA is an estimate based on preparation time and approximate distance.
- Order lifecycle status is derived from elapsed time rather than a separate background simulation service.
- Automated proactive delivery notifications are not implemented.
- Evaluation results depend on successful completion of LLM-backed test runs and available API quota.
- The current application is a prototype until public deployment is completed.
11. Design Principle
Twiggy Genie follows a separation-of-responsibilities approach:

The AI agent handles conversational understanding and tool selection, while the MCP backend enforces critical commerce and safety operations.

This architecture combines flexible AI interactions with predictable transaction validation.
