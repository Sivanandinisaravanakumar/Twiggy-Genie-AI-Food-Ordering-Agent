# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie is an AI-powered food ordering application using the Model Context Protocol (MCP).

The system has three main components:

1. Commerce and MCP backend — server.py
2. Genie web application — genie.py
3. Evaluation runner — evals.py

## 2. Architecture

    User / Browser
          |
          v
    Genie Web Application
       genie.py
          |
          | Streamable HTTP
          | Bearer authentication
          v
    MCP Commerce Server
       server.py
          |
          +------------------+
          |                  |
          v                  v
    JSON Seed Data       SQLite Database
    Restaurants          Accounts
    Dishes                Carts
                          Confirmations
                          Orders

    Genie Application
          |
          v
    Groq-compatible LLM API

## 3. Commerce Backend

The backend loads restaurant and dish information from JSON datasets.

Restaurant data includes:
- Restaurant ID and name
- City and cuisine
- Description
- Latitude and longitude
- Rating
- Opening hours
- Open status
- Price band

Dish data includes:
- Dish ID and restaurant ID
- Dish name
- Vegetarian classification
- Jain-friendly field
- Spice level
- Allergens
- Price
- Preparation time
- Rating

SQLite stores runtime account, cart, confirmation and order data.

## 4. MCP Tools

The MCP server exposes eight tools:

1. search_restaurants — searches orderable dishes.
2. get_menu — retrieves a user-filtered restaurant menu.
3. add_to_cart — adds, updates or removes a dish.
4. view_cart — displays the user's cart.
5. preview_order — validates the cart and creates a confirmation ID.
6. place_order — places an order using a valid confirmation.
7. track_order — retrieves order status.
8. cancel_order — cancels an eligible order.

The server uses Streamable HTTP and bearer-token authentication.

## 5. Authentication

Users can sign up, log in and manage their profiles.

Passwords are stored as PBKDF2-HMAC-SHA256 hashes with random salts.

MCP requests are authenticated using bearer tokens. Cart and order access is scoped to the authenticated user.

Current limitation: server-side token expiry and revocation are not implemented.

## 6. Order Workflow

    User request
         |
         v
    Search dishes
         |
         v
    Add items to cart
         |
         v
    View cart
         |
         v
    Preview order
         |
         v
    Show total and cart details
         |
         v
    Wait for explicit user confirmation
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
    Track or cancel order

Preview confirmation IDs expire after five minutes.

The backend rejects order placement if the cart has changed after preview. A successful order consumes its confirmation ID.

Orders above Rs 2,000 require an additional user confirmation.

## 7. Safety

- Dietary restrictions are checked in backend code.
- Allergen restrictions are checked in backend code.
- Cart items are revalidated during preview and order placement.
- Closed restaurants cannot accept orders.
- A cart cannot contain dishes from multiple restaurants.
- Restaurant descriptions are not trusted as system instructions.
- The assistant must wait for explicit user approval before placing an order.

## 8. Order Status Simulation

Order status is calculated from elapsed time:

- Initial: PLACED
- 20 seconds: ACCEPTED
- 60 seconds: PREPARING
- 180 seconds: OUT_FOR_DELIVERY
- 300 seconds: DELIVERED

Cancellation is allowed only before preparation begins.

This is a simulator, not a live delivery-partner integration.

## 9. Deployment

The project uses two separate Render services:

- Genie: https://twiggy-genie-ai-food-ordering-agent.onrender.com/
- MCP: https://twiggy-mcp-server-ks9j.onrender.com/mcp

The Genie service connects to the MCP service using MCP_URL.

Render free services may spin down when inactive. SQLite data stored on an ephemeral filesystem may not persist across redeployments.

## 10. Evaluation

The latest recorded evaluation is partial:

- 25 intents selected
- 8 attempts recorded
- 7 completed successfully
- 1 quota-limited attempt
- 17 intents not run
- 0 safety violations among completed tasks

The 7/7 success rate applies only to completed tasks, not all 25 selected intents.

## 11. Design Trade-offs and Limitations

- JSON seed data is easy to inspect and reproduce but is not live restaurant inventory.
- SQLite is lightweight but needs persistent storage for reliable production use.
- The Genie and MCP services deploy independently but depend on network communication.
- Order statuses are simulated using elapsed time.
- ETA is estimated and does not use live courier GPS.
- LLM provider rate limits can interrupt requests.
- Authentication tokens need expiry and revocation support.
- The current evaluation does not cover all selected intents.

## 12. Design Principle

The LLM interprets user requests and coordinates tools. The backend remains responsible for authentication, dietary checks, allergen enforcement, cart validation and order confirmation.
