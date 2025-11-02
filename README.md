# Vapi Realflow Webhook Server

A production-ready FastAPI webhook server that receives, processes, and logs inbound commercial real estate AI calls from Vapi. Automatically extracts caller information, qualification data, and call analysis from Vapi's end-of-call reports and stores everything in a PostgreSQL database.

## ✨ Features

- 🔔 **Webhook Integration** - Receives `end-of-call-report` messages from Vapi
- 📝 **Smart Data Extraction** - Automatically parses call summaries to extract:
  - Contact information (name, email, phone)
  - Qualification data (inquiry type, property details, location, budget)
  - Call analysis (sentiment, lead score, urgency)
- 🗄️ **PostgreSQL Storage** - Stores all call data in a NeonDB PostgreSQL database
- 📊 **RESTful API** - Query calls, view statistics, and filter hot leads
- 📋 **Comprehensive Logging** - Console logs, file logs, and JSON call records
- 🚀 **Production Ready** - Error handling, validation, and structured codebase

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Data Extraction](#data-extraction)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Development](#development)

## 🚀 Quick Start

```bash
# 1. Clone or download the project
cd realflow.co

# 2. Create .env file (copy from .env.example)
cp .env.example .env
# Edit .env with your credentials

# 3. Install dependencies
uv sync

# 4. Run the server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 5. In another terminal, expose with ngrok
ngrok http 8000

# 6. Configure Vapi webhook URL in dashboard
# Use: https://your-ngrok-url.ngrok.io/webhook/vapi
```

## 📦 Prerequisites

- **Python 3.9+**
- **UV Package Manager** - [Install UV](https://github.com/astral-sh/uv)
- **NeonDB PostgreSQL** - [Sign up free](https://neon.tech) (or use any PostgreSQL database)
- **Vapi Account** - [Get Vapi API keys](https://dashboard.vapi.ai)
- **ngrok** (for local testing) - [Download ngrok](https://ngrok.com/download)

## 💻 Installation

### Step 1: Install UV (if not already installed)

**Windows (PowerShell):**
```powershell
irm https://astral.sh/uv/install.ps1 | iex
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Step 2: Install Project Dependencies

```bash
# Navigate to project directory
cd realflow.co

# Install all dependencies
uv sync
```

This will install:
- FastAPI - Web framework
- Uvicorn - ASGI server
- SQLAlchemy - Database ORM
- psycopg2-binary - PostgreSQL driver
- Pydantic Settings - Environment configuration
- python-dotenv - Environment variable management

## ⚙️ Configuration

### Step 1: Create Environment File

Copy the example file and add your credentials:

```bash
# Copy template
cp .env.example .env

# Edit .env with your actual values
# Windows: notepad .env
# Mac/Linux: nano .env
```

### Step 2: Get NeonDB Connection String

1. Go to [Neon.tech](https://neon.tech) and sign up/login
2. Create a new project (e.g., "vapi-realflow")
3. Go to Dashboard → Connection Details
4. Copy the connection string
5. Add `?sslmode=require` at the end

**Example:**
```
postgresql://user:password@ep-xxxxx.us-east-2.aws.neon.tech/neondb?sslmode=require
```

### Step 3: Get Vapi API Keys

1. Go to [Vapi Dashboard](https://dashboard.vapi.ai)
2. Navigate to Settings → API Keys
3. Copy your **Public Key** and **Private Key**

### Step 4: Configure .env File

Edit `.env` with your actual values:

```env
# Database Configuration
DATABASE_URL=postgresql://user:password@ep-xxxxx.neon.tech/neondb?sslmode=require

# Vapi API Credentials
VAPI_PUBLIC_KEY=your_vapi_public_key_here
VAPI_PRIVATE_KEY=your_vapi_private_key_here

# Server Configuration
PORT=8000
ENVIRONMENT=development
DEBUG=true

# Webhook Configuration
WEBHOOK_PATH=/webhook/vapi
```

## 🎯 Usage

### Start the Webhook Server

**Command to start the FastAPI webhook server:**

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**What this does:**
- `uv run` - Runs the command using UV's environment
- `uvicorn` - ASGI server for FastAPI
- `app.main:app` - Points to the FastAPI app instance
- `--reload` - Auto-reload on code changes (for development)
- `--host 0.0.0.0` - Listen on all network interfaces
- `--port 8000` - Server port (change if needed)

You should see:
```
INFO: Starting Realflow Webhook Server...
INFO: Database initialized successfully
INFO: Webhook URL: http://localhost:8000/webhook/vapi
INFO: Dashboard: http://localhost:8000/webhook/calls
INFO: Application startup complete.
```

### Expose with ngrok (for Vapi webhook)

Since Vapi needs to reach your webhook over the internet:

```bash
# In a new terminal
ngrok http 8000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok-free.app`)

### Configure Vapi Webhook

1. Go to [Vapi Dashboard](https://dashboard.vapi.ai)
2. Select your assistant
3. Navigate to **"Server Messages"** or **"Webhooks"** section
4. Enable **`end-of-call-report`** event
5. Set webhook URL: `https://your-ngrok-url.ngrok-free.app/webhook/vapi`
6. Save configuration

> **Note:** Make sure to enable `end-of-call-report` in the **Server Messages** section, not Client Messages. Client Messages are for frontend/browser applications.

### Verify It Works

1. Make a test call to your Vapi number
2. Complete the call
3. Wait 30-60 seconds for Vapi's analysis pipeline
4. Check your server logs - you should see the call being processed
5. View the data:
   ```bash
   # Get all calls
   curl http://localhost:8000/webhook/calls
   
   # Get latest call details
   curl http://localhost:8000/webhook/calls/{call_id}
   ```

## 📚 API Documentation

### Interactive Documentation

Once the server is running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/webhook/vapi` | Receive webhook from Vapi (main endpoint) |
| `GET` | `/webhook/calls` | Get all calls with pagination |
| `GET` | `/webhook/calls/{call_id}` | Get specific call by ID |
| `GET` | `/webhook/leads/hot` | Get all hot leads |
| `GET` | `/webhook/stats` | Get call statistics |
| `GET` | `/health` | Health check endpoint |
| `GET` | `/` | Root endpoint with API info |

### Endpoint Examples

#### Get All Calls

```bash
curl http://localhost:8000/webhook/calls?limit=50&offset=0
```

**Response:**
```json
{
  "total": 10,
  "limit": 50,
  "offset": 0,
  "calls": [
    {
      "call_id": "019a435f-a819-7aaa-a8a5-3dae6c0283dd",
      "caller_name": "Pradeep Sharma",
      "caller_email": "sharmapradip1998@gmail.com",
      "caller_phone": "9423581021",
      "inquiry_type": "Buy",
      "location": "Germany",
      "lead_score": "warm",
      "call_sentiment": "Positive",
      "created_at": "2025-11-02T07:04:41.683988"
    }
  ]
}
```

#### Get Call Statistics

```bash
curl http://localhost:8000/webhook/stats
```

**Response:**
```json
{
  "total_calls": 25,
  "leads": {
    "hot": 8,
    "warm": 12,
    "cold": 5
  },
  "positive_sentiment": 20
}
```

#### Get Hot Leads

```bash
curl http://localhost:8000/webhook/leads/hot
```

## 🔍 Data Extraction

The system automatically extracts structured data from Vapi's `end-of-call-report` summary. It supports **both markdown list format and paragraph format** summaries.

### Extracted Fields

**Contact Information:**
- Name
- Email
- Phone

**Qualification Data:**
- Inquiry Type (buy/lease/sell/invest)
- Property Type (residential/commercial/office/retail/etc.)
- Location
- Budget/Deal Size
- Timeline/Urgency

**Call Analysis:**
- Sentiment (positive/neutral/negative)
- Lead Score (hot/warm/cold)
- Full Transcript
- Call Summary

### Extraction Methods

The parser intelligently handles:

1. **Markdown Format:**
   ```
   ### Caller Information
   - Name: John Doe
   - Email: john@example.com
   - Phone: 1234567890
   ```

2. **Paragraph Format:**
   ```
   John Doe (1234567890, john@example.com) called seeking to buy 
   a residential property in New York. Budget is $500,000...
   ```

The system automatically detects the format and extracts all available data.

## 🗄️ Database Schema

### `call_logs` Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key (auto-generated) |
| `call_id` | String | Vapi call ID (unique, indexed) |
| **Contact Information** |
| `caller_name` | String | Caller's full name |
| `caller_email` | String | Caller's email address |
| `caller_phone` | String | Caller's phone number |
| **Qualification Data** |
| `caller_role` | String | owner/investor/broker/developer/tenant |
| `inquiry_type` | String | buy/lease/sell/invest |
| `asset_details` | String | Property type details |
| `location` | String | Desired location or address |
| `deal_size` | String | Budget or deal size |
| `urgency` | String | Timeline urgency |
| **Call Analysis** |
| `call_summary` | Text | AI-generated call summary |
| `transcript` | Text | Full call transcript |
| `key_requirements` | JSON | List of requirements |
| `call_sentiment` | String | positive/neutral/negative |
| `lead_score` | String | hot/warm/cold |
| `has_current_broker` | Boolean | Whether caller has a broker |
| **Metadata** |
| `call_status` | String | Call status from Vapi |
| `call_type` | String | Call type (webCall/phoneCall) |
| `phone_number_id` | String | Vapi phone number ID |
| `vapi_created_at` | String | Vapi timestamp |
| `vapi_updated_at` | String | Vapi timestamp |
| `created_at` | DateTime | Database insert time |
| `updated_at` | DateTime | Database update time |
| `raw_payload` | JSON | Complete Vapi payload (for debugging) |

## 🚢 Deployment

### Render.com (Recommended)

1. Create account at [Render](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Build Command:** `uv sync`
   - **Start Command:** `uv run uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Environment:** Python 3.9+
5. Add environment variables (from your `.env` file)
6. Deploy!

### Railway.app

1. Create account at [Railway](https://railway.app)
2. Click "New Project" → "Deploy from GitHub"
3. Connect your repository
4. Add environment variables
5. Deploy automatically!

### Other Platforms

Works on any platform that supports Python:
- **Heroku** - Use `Procfile` with uvicorn
- **AWS** - Lambda with FastAPI adapter, or ECS/EC2
- **Google Cloud** - Cloud Run or App Engine
- **Azure** - App Service or Container Instances
- **DigitalOcean** - App Platform or Droplets

## 🔧 Troubleshooting

### Issue: Database Connection Error

**Error:**
```
Error: could not connect to server
```

**Solutions:**
- Verify `DATABASE_URL` in `.env` is correct
- Ensure `?sslmode=require` is at the end of connection string
- Check NeonDB project is active (not paused)
- Verify network/firewall allows PostgreSQL connections

### Issue: Module Not Found

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
uv sync  # Install all dependencies
```

### Issue: Webhook Not Receiving Calls

**Symptoms:**
- Calls complete but no data in database
- No logs in server terminal

**Solutions:**
1. **Verify ngrok is running:**
   ```bash
   ngrok http 8000
   # Copy the HTTPS URL (not HTTP)
   ```

2. **Check Vapi Configuration:**
   - Webhook URL: `https://your-url.ngrok.io/webhook/vapi`
   - Event enabled: **`end-of-call-report`** (in Server Messages, not Client Messages)
   - Make sure it's a Server Message, not Client Message

3. **Check Server Logs:**
   - Look for "=== WEBHOOK RECEIVED ===" messages
   - If you see `status-update` but not `end-of-call-report`, wait longer (30-60 seconds)

4. **Verify Endpoint:**
   ```bash
   # Test webhook endpoint directly
   curl -X POST http://localhost:8000/webhook/vapi \
     -H "Content-Type: application/json" \
     -d '{"message": {"type": "end-of-call-report", "call": {"id": "test"}}}'
   ```

### Issue: Data Not Extracting from Summary

**Symptoms:**
- Calls are saved but fields are `null`

**Solutions:**
- Check if Vapi is generating summaries (enable Analysis features in Vapi)
- Check server logs for "Extracted data" messages
- Review `raw_payload` in database to see actual summary format
- The parser supports both markdown and paragraph formats

### Issue: Environment Variable Errors

**Error:**
```
ValidationError: field required
```

**Solution:**
- Create `.env` file in project root
- Copy from `.env.example` and fill in actual values
- Ensure all required variables are set (see Configuration section)

## 💻 Development

### Project Structure

```
realflow.co/
├── app/
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # FastAPI app & startup
│   ├── models/
│   │   ├── __init__.py
│   │   └── call_log.py          # SQLAlchemy database model
│   ├── routes/
│   │   ├── __init__.py
│   │   └── webhook.py           # Webhook endpoints & data extraction
│   ├── services/
│   │   ├── __init__.py
│   │   ├── database.py           # DB connection & session management
│   │   └── logger.py            # Logging configuration
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── vapi_webhook.py      # Pydantic validation schemas
│   └── config/
│       ├── __init__.py
│       └── settings.py          # Environment configuration
├── logs/
│   ├── webhook.log              # Application logs
│   └── calls.json               # JSON call records
├── pyproject.toml               # UV project config & dependencies
├── .env.example                 # Environment template
├── .env                         # Your credentials (not in git)
└── README.md                    # This file
```

### Adding New Fields

1. **Update Database Model** (`app/models/call_log.py`):
   ```python
   new_field = Column(String, nullable=True)
   ```

2. **Update Schema** (`app/schemas/vapi_webhook.py`):
   ```python
   new_field: Optional[str] = None
   ```

3. **Update Parser** (`app/routes/webhook.py`):
   ```python
   new_field = extract_field(summary, "New Field")
   ```

4. **Restart Server** - Database will auto-create new column

### Running Tests

```bash
# Install test dependencies
uv add --dev pytest pytest-asyncio httpx

# Run tests
uv run pytest
```

### Code Quality

```bash
# Format code
uv add --dev black
uv run black app/

# Lint code
uv add --dev flake8
uv run flake8 app/

# Type checking
uv add --dev mypy
uv run mypy app/
```

## 📖 Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | ✅ Yes | - | PostgreSQL connection string |
| `VAPI_PUBLIC_KEY` | ✅ Yes | - | Vapi public API key |
| `VAPI_PRIVATE_KEY` | ✅ Yes | - | Vapi private API key |
| `PORT` | No | `8000` | Server port |
| `ENVIRONMENT` | No | `development` | Environment name |
| `DEBUG` | No | `true` | Enable debug mode |
| `WEBHOOK_PATH` | No | `/webhook/vapi` | Webhook endpoint path |

## 📝 Logging

The application provides comprehensive logging:

- **Console Logs** - Real-time call processing with formatted output
- **File Logs** - `logs/webhook.log` for all application logs
- **JSON Logs** - `logs/calls.json` for structured call data

To view logs:
```bash
# View application logs
tail -f logs/webhook.log

# View call records
cat logs/calls.json | jq
```

## 🤝 Support & Resources

- **Vapi Documentation:** https://docs.vapi.ai
- **FastAPI Documentation:** https://fastapi.tiangolo.com
- **NeonDB Documentation:** https://neon.tech/docs
- **UV Documentation:** https://github.com/astral-sh/uv

## 📄 License

MIT License - feel free to use for your projects!

## 👏 Credits

Built for **Apex Property Group**'s commercial real estate AI voice agent integration.

---

**Questions or Issues?** Check the [Troubleshooting](#troubleshooting) section or review the server logs for detailed error messages.
