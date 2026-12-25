# Twiggy Genie 🍃
### AI-Powered Food Ordering Agent with MCP and Safety-Aware Commerce

Twiggy Genie is an AI-powered food ordering assistant that helps users discover restaurants, explore dishes, manage their cart, preview orders, and track or cancel placed orders through natural-language conversations.

Built around a Model Context Protocol (MCP) server and an AI agent, the system combines conversational intelligence with code-enforced food safety and order-confirmation rules.

## 1. Problem Statement

Traditional food ordering interfaces require users to navigate multiple pages, manually filter dishes, and manage their orders through separate steps.

Twiggy Genie explores a conversational alternative where users can express their food preferences naturally while the system handles restaurant discovery, dietary filtering, cart management, and order operations.

The key objective is to make food ordering more convenient without compromising dietary restrictions or order-confirmation safety.

## 2. Key Features

- **Natural-language food ordering:** Interact with Genie using conversational messages.
- **Restaurant discovery:** Search for matching dishes and restaurants using available filters.
- **Dietary safety:** Apply vegetarian, Jain, and allergen restrictions.
- **Menu exploration:** Retrieve restaurant menus using actual restaurant IDs.
- **Smart cart management:** Add dishes and review cart contents.
- **Order preview:** Calculate the order total before confirmation.
- **Confirmation-based ordering:** Require explicit user confirmation before placing an order.
- **Order tracking:** Retrieve order status using an order ID.
- **Order cancellation:** Cancel existing orders through the commerce tools.
- **Visible tool activity:** Display the MCP tools called and their results in the web interface.
- **Automatic demo access:** Generate demo access automatically for first-time website visitors.

## 3. System Architecture

The project contains three main layers:

**Frontend**
- HTML, CSS and JavaScript.
- Conversational chat interface.
- Tool Activity panel.
- Live cart display.
- Automatic demo-token initialization.

**AI Agent**
- Python-based Genie agent.
- OpenAI-compatible LLM API integration.
- Groq-compatible configuration.
- MCP tool selection and execution.
- Conversation history and tool-result handling.

**Commerce Backend**
- Python MCP server.
- Streamable HTTP transport.
- Bearer-token authentication.
- SQLite-based user, cart and order storage.
- Dataset-driven restaurant and dish information.
- Code-level dietary and order safety validation.

### Architecture Flow

User → Genie Web Interface → AI Agent → MCP Server → Commerce Tools → SQLite and Dataset

Tool results return to the AI agent, which generates a conversational response for the user.

## 4. MCP Tools

Twiggy Genie exposes eight commerce tools:

| Tool | Description |
|---|---|
| `search_restaurants` | Search matching dishes and restaurants |
| `get_menu` | Retrieve a restaurant menu |
| `add_to_cart` | Add a selected dish |
| `view_cart` | View cart contents |
| `preview_order` | Preview items and total |
| `place_order` | Place a confirmed order |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an existing order |

The tools operate on actual IDs returned by the commerce backend rather than invented identifiers.

## 5. Safety and Reliability

Safety is enforced in the backend wherever possible instead of depending entirely on the language model.

### Dietary and Allergen Validation
- User dietary preferences are stored in the authenticated profile.
- Allergen restrictions are checked against dish information.
- Dietary validation is applied during search and order operations.

### Order Confirmation
- Adding items does not automatically place an order.
- The agent previews the order before requesting confirmation.
- A confirmation ID is generated for the preview.
- Confirmation IDs are user-specific, single-use and expire after five minutes.
- The backend validates the cart and confirmation before placing an order.

### Prompt-Injection Protection
Restaurant descriptions are not returned to the model, reducing the risk of untrusted restaurant text influencing agent behavior.

## 6. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| AI integration | OpenAI-compatible LLM API |
| LLM provider configuration | Groq-compatible API |
| Agent interface | Python |
| MCP framework | Model Context Protocol |
| MCP transport | Streamable HTTP |
| Backend framework | Starlette |
| Data validation | Pydantic |
| HTTP client | HTTPX |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Configuration | python-dotenv |

## 7. Project Structure

```text
twiggy-genie/
│
├── data/
│   ├── restaurants.json
│   ├── dishes.json
│   └── intents.json
│
├── server.py
├── genie.py
├── new_page.html
├── evals.py
├── requirements.txt
├── README.md
├── ARCHITECTURE.md
└── .gitignore
```

Local database files, environment secrets, virtual environments and backup files are excluded from the public repository.

## 8. Installation and Setup

### Prerequisites
- Python 3.11 or later.
- pip.
- A compatible LLM API key.
- Restaurant and dish datasets.

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd twiggy-genie
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root:

```env
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_API_KEY=YOUR_API