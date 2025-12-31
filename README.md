# Welcome to your Lovable project

## Project info

**URL**: https://lovable.dev/projects/1d2d7643-611a-4862-9a99-c198ca83c712

## How can I edit this code?

There are several ways of editing your application.

**Use Lovable**

Simply visit the [Lovable Project](https://lovable.dev/projects/1d2d7643-611a-4862-9a99-c198ca83c712) and start prompting.

Changes made via Lovable will be committed automatically to this repo.

**Use your preferred IDE**

If you want to work locally using your own IDE, you can clone this repo and push changes. Pushed changes will also be reflected in Lovable.

The only requirement is having Node.js & npm installed - [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating)

Follow these steps:

```sh
# Step 1: Clone the repository using the project's Git URL.
git clone <YOUR_GIT_URL>

# Step 2: Navigate to the project directory.
cd <YOUR_PROJECT_NAME>

# Step 3: Install the necessary dependencies.
npm i

# Step 4: Start the development server with auto-reloading and an instant preview.
npm run dev
```

**Edit a file directly in GitHub**

- Navigate to the desired file(s).
- Click the "Edit" button (pencil icon) at the top right of the file view.
- Make your changes and commit the changes.

**Use GitHub Codespaces**

- Navigate to the main page of your repository.
- Click on the "Code" button (green button) near the top right.
- Select the "Codespaces" tab.
- Click on "New codespace" to launch a new Codespace environment.
- Edit files directly within the Codespace and commit and push your changes once you're done.

## What technologies are used for this project?

This project is built with:

- Vite
- TypeScript
- React
- shadcn-ui
- Tailwind CSS

## How can I deploy this project?

Simply open [Lovable](https://lovable.dev/projects/1d2d7643-611a-4862-9a99-c198ca83c712) and click on Share -> Publish.

## Can I connect a custom domain to my Lovable project?

Yes, you can!

To connect a domain, navigate to Project > Settings > Domains and click Connect Domain.

Read more here: [Setting up a custom domain](https://docs.lovable.dev/tips-tricks/custom-domain#step-by-step-guide)


Backend Project Readme is given below

# Boutique Work Orders Management System

A FastAPI-based backend application for managing work orders in a boutique business.

## Features

- **Client Management**: Store and manage client information
- **Work Order Management**: Create, edit, and track work orders
- **Billing System**: Handle total and paid amounts, and calculate due balances.
- **Payment History**: Track all changes to order payments with timestamps.
- **Status Tracking**: Track order progress from placement to delivery
- **Priority Management**: Sort orders by delivery dates and urgency
- **Query System**: Advanced filtering and search capabilities
- **Master Dashboard**: Summary statistics and overdue tracking
- **Image Uploads**: Attach images to work orders.

## Project Structure

```
boutique_work_orders/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration and session management
│   ├── models.py            # SQLAlchemy database models
│   ├── schemas.py           # Pydantic models for request/response
│   ├── crud.py              # Database operations
│   └── routers/
│       ├── __init__.py
│       ├── work_orders.py   # Work order endpoints
│       ├── clients.py       # Client management endpoints
│       └── dashboard.py     # Dashboard and summary endpoints
├── requirements.txt         # Python dependencies
├── README.md               # Project documentation
├── setup.py                # Setup script
└── run_server.py           # Server startup script
```

## Local Development Setup

Here’s a step-by-step guide to get the application running on your local machine.

### Prerequisites
- Python 3.8 or higher
- Node.js and npm

### 1. Backend Setup

The backend needs to be running first so the frontend can communicate with it.

*   **Automated Setup (Recommended):**
    1.  Navigate to the project directory: `C:\Users\kvs\Desktop\rjb_boutique`
    2.  Double-click or run the `setup_venv.bat` file. This will create a Python virtual environment.
    3.  Double-click or run the `run_with_venv.bat` file. This will start the backend server.

*   **Manual Setup:**
    1.  Open a terminal.
    2.  Create and activate a virtual environment:
        ```bash
        python -m venv C:\Users\kvs\Desktop\venv_boutique C:\Users\kvs\Desktop\venv_boutique\Scripts\activate
        ```
    3.  Install the required Python packages:
        ```bash
        pip install -r requirements.txt
        ```
    4.  Start the server:
        ```bash
        python run_server.py
        ```

Once the backend is running, you can access the API documentation at **http://localhost:8000/docs**.

### 2. Frontend Setup

With the backend running, you can now start the frontend.

1.  Open a new terminal.
2.  Navigate to the project directory: `C:\Users\kvs\Desktop\rjb_boutique`
3.  Install the necessary JavaScript packages:
    ```bash
    npm install
    ```
4.  Start the development server:
    ```bash
    npm run dev
    ```

Your browser should automatically open to the application. If not, you can access it at the URL provided in the terminal (usually `http://localhost:5173`).

## API Endpoints

### Work Order Management

#### A) Create Work Order
- **POST** `/work-orders/`
- Creates a new work order with client and billing information
- **Input**: Client details, delivery date, billing info
- **Output**: Created work order with assigned ID

#### B) Get Client Summary
- **GET** `/clients/summary/{client_id}`
- **GET** `/clients/summary/mobile/{mobile_number}`
- Retrieve all work orders for a specific client
- **Input**: Client ID or Mobile Number
- **Output**: Client info and associated work orders

#### C) Get Priority List
- **GET** `/work-orders/priority`
- **Query Parameters**: 
  - `sort_order`: "asc" or "desc" (default: "asc")
- Sorted list of work orders by delivery date
- **Output**: Work orders sorted by expected delivery date

#### D) Filter Orders
- **GET** `/work-orders/filter`
- **Query Parameters**:
  - `delivery_date`: Filter by specific delivery date
  - `delivery_window_start`: Start of delivery window
  - `delivery_window_end`: End of delivery window
  - `overdue_only`: Boolean to show only overdue orders
- **Output**: Filtered list of work orders

#### E) Master Page Summary
- **GET** `/dashboard/summary`
- Comprehensive dashboard statistics
- **Output**: 
  - Total work orders
  - Active work orders
  - Overdue work orders
  - Orders due in 1 day

### Additional Endpoints

- **GET** `/work-orders/` - List all work orders
- **GET** `/work-orders/{order_id}` - Get specific work order
- **PUT** `/work-orders/{order_id}` - Update work order
- **DELETE** `/work-orders/{order_id}` - Delete work order
- **GET** `/clients/` - List all clients
- **POST** `/clients/` - Create new client

## Data Models

### Work Order Status Enum
- `Order Placed`
- `Started`
- `Finished`
- `Delivered - Fully Paid`
- `Delivered – Payment Pending`

### Client Information
- Client ID (auto-generated)
- Mobile Number (10 digits, validated)
- Email (optional, validated)
- Name and other details

### Work Order Details
- Order Date (auto-captured)
- Expected Delivery Date (DD/MM/YYYY HH.MM AM/PM)
- Status tracking
- Billing information (total and paid)

## Database

The application uses a local SQLite database (`boutique_orders_v2.db`) which is created automatically when the application starts. The database includes:

- **clients** table: Client information
- **work_orders** table: Work order details and billing info
- **payment_history** table: A log of all payment-related changes to a work order.

For production environments, it is recommended to switch to a more robust database like PostgreSQL or MySQL. This can be configured in `app/database.py`.

## Image Uploads

Images are uploaded to the `/uploads` directory in the project's root. This is suitable for local development.

For a production environment like AWS, it is highly recommended to use a cloud storage service like Amazon S3. This would involve:
1.  Creating an S3 bucket.
2.  Configuring the application with AWS credentials.
3.  Modifying the image upload logic to upload files to S3 instead of the local filesystem.

## Frontend Integration

This backend is designed to be frontend-agnostic and can be easily integrated with:
- React/Vue.js/Angular applications
- Mobile applications
- Desktop applications
- Any system that can consume REST APIs

The comprehensive API documentation available at `/docs` provides all necessary information for frontend integration.

## Development

### Adding New Features
1. Add new models in `models.py`
2. Create corresponding Pydantic schemas in `schemas.py`
3. Implement CRUD operations in `crud.py`
4. Add API endpoints in appropriate router files
5. Update documentation

### Database Migrations
For production use, consider implementing Alembic for database migrations:
```bash
pip install alembic
alembic init alembic
```

## Production Deployment

For production deployment:
1. Use a production WSGI server like Gunicorn
2. Configure environment variables for database and security
3. Set up proper logging
4. Implement authentication and authorization
5. Use PostgreSQL or MySQL instead of SQLite for better performance

## Support

For issues or questions, refer to the FastAPI documentation: https://fastapi.tiangolo.com/
