# Twiggy Genie – System Architecture

## 1. Overview

Twiggy Genie is an AI-powered conversational food ordering system built using a Python-based AI agent and a Model Context Protocol (MCP) commerce server.

The architecture separates conversational intelligence from critical commerce operations. The AI agent understands user requests and selects tools, while the backend validates dietary restrictions, cart operations and order confirmations.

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
                    v
          +---------------------+
          |    Genie Agent      |
          |    genie.py         |
          |                     |
          | LLM Integration     |
          | Conversation Logic  |
          | Tool Selection       |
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
      |             | | Orders      |
      +-------------+ +-------------+
```

## 3. Main Components

### 3.1 Frontend – Genie Web Interface

File: `new_page.html`

The frontend provides:
- Conversational chat interface.
- User message input.
- Automatic demo-token initialization.
- Visible MCP Tool Activity.
- Live cart display.
- Order response presentation.

The frontend communicates with the Genie application through HTTP endpoints.

### 3.2 AI Agent – Genie

File: `genie.py`

The Genie agent is responsible for:
- Understanding natural-language requests.
- Maintaining conversation history.
- Communicating with the configured LLM provider.
- Discovering available MCP tools.
- Selecting and executing relevant tools.
- Processing tool results.
- Generating user-friendly responses.

The application currently uses request-response JSON handling for chat interactions rather than token-by-token streaming.

### 3.3 MCP Commerce Server

File: `server.py`

The MCP server exposes commerce operations through Streamable HTTP.

It handles:
- Bearer-token authentication.
- User profile retrieval.
- Dietary and allergen validation.
- Restaurant and dish searches.
- Cart operations.
- Order previews.
- Order placement.
- Order tracking and cancellation.

### 3.4 Data and Storage

**JSON datasets**
- `restaurants.json`: Restaurant information.
- `dishes.json`: Dish details, prices, dietary information and other attributes.
- `intents.json`: Sample evaluation intents.

**SQLite database**

The local database stores user profiles, shopping carts and order-related information.

## 4. MCP Tool Execution Flow

The system exposes eight MCP tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

The AI agent selects tools based on the user's request and uses actual IDs returned by previous tool calls.

## 5. Order Placement Workflow

```text
User requests food
        |
        v
Search matching dishes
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
Ask for confirmation
        |
        v
User explicitly confirms
        |
        v
Validate confirmation ID
        |
        v
Place order
        |
        v
Return order details
```

Order placement is separated from cart management. A preview generates a confirmation ID that is user-specific, single-use and expires after five minutes.

## 6. Safety Architecture

Safety-critical checks are implemented in the backend.

### Dietary Restrictions

The backend checks the user's dietary profile and filters or validates dishes according to applicable restrictions.

### Allergen Protection

Dish allergen information is checked against the user's declared allergens during relevant commerce operations.

### Transaction Safety

- An order preview is required before placement.
- A valid confirmation ID is required.
- Confirmation IDs expire after five minutes.
- Confirmation IDs cannot be reused.
- Cart contents are validated before order placement.

### Untrusted Data

Restaurant descriptions are excluded from model-facing search results to reduce exposure to potentially malicious instructions embedded in external content.

## 7. Authentication Flow

1. The frontend requests demo access.
2. The Genie application forwards the request to the MCP server.
3. The MCP server generates a random bearer token.
4. The token is associated with a user profile in SQLite.
5. The frontend stores the token in browser local storage.
6. Genie sends the token in the Authorization header when connecting to the MCP server.
7. The MCP server validates the token before processing authenticated operations.

The current implementation provides automatic demo access, not a complete registration and login system.

## 8. Evaluation Architecture

File: `evals.py`

The evaluation script runs up to 25 sample intents against the application.

It checks:
- Dietary violations.
- Allergen violations.
- Budget violations.
- Unconfirmed order placement.
- Tool usage.
- Execution time.
- Token consumption.

Evaluation results are written to `eval_results.json`.

This is a safety-focused evaluation and does not represent a complete measure of conversational answer quality.

## 9. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Agent | Python |
| LLM Integration | OpenAI-compatible API |
| LLM Provider | Groq-compatible endpoint |
| MCP | Model Context Protocol |
| Transport | Streamable HTTP |
| Backend | Starlette |
| Validation | Pydantic |
| HTTP Client | HTTPX |
| Database | SQLite |
| Dataset | JSON |

## 10. Current Architecture Limitations

- Chat responses are request-response based, not token-streamed.
- Full user registration and login are not implemented.
- The current application is a local prototype until public deployment is completed.
- Evaluation focuses on safety checks rather than complete answer-quality benchmarking.

## 11. Design Principle

Twiggy Genie follows a separation-of-responsibilities approach:

**The AI agent handles conversational understanding and tool selection, while the MCP backend enforces critical commerce and safety operations.**

This architecture helps combine flexible AI interactions with predictable transaction validation.