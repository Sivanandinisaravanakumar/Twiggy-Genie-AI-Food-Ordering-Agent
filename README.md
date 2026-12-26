# Twiggy Genie
### AI-Powered Food Ordering Agent with MCP and Safety-Aware Commerce

Twiggy Genie is an AI-powered food ordering assistant that lets users discover restaurants, explore menus, manage carts, preview orders, and track or cancel orders through natural-language conversations.

It uses a Model Context Protocol (MCP) server and an AI agent to connect conversational requests with commerce operations, while enforcing dietary and order-confirmation rules.

**Project description**
- Order food from natural-language conversations using an AI assistant.
- Connect restaurant discovery, carts, and orders through eight authenticated MCP tools.
- Protect users with backend-enforced dietary, allergen, and confirmation checks.

## 1. Problem Statement

Traditional food-ordering apps require users to navigate multiple screens and manually manage restaurant discovery, menu selection, and checkout.

Twiggy Genie explores a conversational alternative: users describe what they want, and the agent uses commerce tools to find restaurants, manage the cart, and prepare an order for confirmation.

## 2. Key Features

- Natural-language food ordering through a streaming chat interface.
- Restaurant discovery with cuisine, vegetarian, price, rating, and ETA filters.
- Menu retrieval and dish selection.
- Cart management and order-total calculation.
- Order preview with an expiring confirmation ID.
- Explicit confirmation before placing an order.
- Two explicit confirmations for orders above Rs. 2,000; the second confirmation is processed directly without another LLM request.
- Dietary and allergen checks enforced by backend code.
- Order tracking and cancellation.
- Visible MCP tool activity in the web interface.
- Email/password signup and login.
- User profiles with dietary preference, allergens, delivery address, and budget.
- Per-user carts and order history.

## 3. System Architecture

Twiggy Genie consists of three main components:

1. **Genie web application** - provides the chat interface, streams responses, displays tool activity, and shows cart information.
2. **Genie agent** - interprets user requests, manages conversation state, and calls the MCP tools through a real Streamable HTTP MCP client.
3. **Twiggy Commerce and MCP server** - exposes restaurant, menu, cart, and order operations through authenticated MCP tools.

The MCP endpoint is `/mcp`.

## 4. MCP Tools

The server exposes these eight tools:

| Tool | Purpose |
|---|---|
| `search_restaurants` | Find restaurants using supported filters |
| `get_menu` | Retrieve a restaurant menu |
| `add_to_cart` | Add a dish to the user's cart |
| `view_cart` | View current cart contents |
| `preview_order` | Calculate the total and create a confirmation ID |
| `place_order` | Place an order after validating confirmation |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an eligible order |

Requests use bearer-token authentication. Cart and order data are scoped to the authenticated user.

## 5. Safety and Reliability

- Backend checks enforce dietary preferences and allergen restrictions.
- Cart and order validation recheck item eligibility.
- Closed restaurants cannot proceed through checkout.
- Order placement requires a valid, unexpired preview confirmation ID.
- The cart is checked again before an order is placed.
- Confirmation IDs are single-use.
- Orders above Rs. 2,000 require an additional confirmation flag.
- Restaurant descriptions are not exposed as trusted agent instructions.

## 6. Technology Stack

- Python
- MCP Python SDK
- Starlette
- Uvicorn
- HTTPX
- Pydantic
- HTML, CSS, and JavaScript
- Groq-compatible OpenAI API
- JSON datasets and SQLite

## 7. Project Structure

```text
twiggy-genie/
|-- data/
|   |-- restaurants.json
|   |-- dishes.json
|   |-- intents.json
|   `-- supporting dataset files
|-- genie.py
|-- server.py
|-- new_page.html
|-- evals.py
|-- eval_results.json
|-- ARCHITECTURE.md
|-- requirements.txt
|-- README.md
`-- .env.example

## 8. Installation and Setup
Requirements
- Python 3.10 or later
- A Groq API key
Install dependencies
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt


Configure environment variables
Create a .env file in the project root:
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
LLM_API_KEY=YOUR_GROQ_API_KEY


Do not commit your .env file or publish your API key.
Run the application
Start the MCP and web application using the project's configured entry point:
python genie.py


Open the local URL printed by the application in your browser.
Run evaluations
python evals.py


Evaluation results depend on available LLM API quota. Check eval_results.json for the recorded results.

Latest recorded evaluation snapshot:
- Intents selected: 25
- Intents executed: 6
- Completed: 5
- Quota-limited: 1
- Not run: 19
- Task successes: 2
- Safety violations among completed runs: 0
- Average tool calls: 1.6
- Average latency: 3.24 seconds
- Total tokens: 18,287
- Estimated cost: Not configured

This is a partial evaluation run, not a completed 25-intent evaluation. Results should be regenerated with sufficient API quota before making broader performance claims.
9. Current Limitations
- Session tokens currently have no expiry or server-side revocation.
- Order lifecycle status is derived from elapsed time rather than a separate background simulation service.
- Automated proactive delivery notifications are not implemented.
- Full evaluation results depend on successful completion of the LLM-backed test runs.
10. Project Summary
Twiggy Genie lets users order food through natural-language conversations.
It connects an AI agent to commerce operations using authenticated MCP tools.
Backend-enforced dietary checks and explicit order confirmations make the workflow safer.
