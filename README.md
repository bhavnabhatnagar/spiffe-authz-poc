# Fun Zone - SPIFFE Authorization Service

A full-stack application demonstrating SPIFFE (Secure Production Identity Framework For Everyone) authorization with multi-scope permissions and token attenuation. Built with Python FastAPI backend and Next.js frontend.

## 🎯 What This Project Does

This project implements a complete SPIFFE-based authorization system with:

1. **Authorization Service Backend** (Python/FastAPI) - Validates SPIFFE SVIDs and makes authorization decisions
2. **Interactive Frontend** (Next.js/React) - Web UI for testing authorization scenarios
3. **Token Attenuation** - Demonstrates how to create restricted tokens from parent tokens
4. **Multi-Scope Authorization** - Request and validate multiple permissions at once

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Fun Zone (Next.js)                      │
│                    http://localhost:3000                    │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │   SPIFFE Authorization Tester (React UI)            │  │
│  │   • Direct Authorization Mode                       │  │
│  │   • Token Attenuation Mode                          │  │
│  │   • Visual Scope Comparison                         │  │
│  └─────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP POST /authorize
                       ↓
┌─────────────────────────────────────────────────────────────┐
│        Authorization Service (Python/FastAPI)               │
│               http://localhost:8001                         │
│                                                             │
│  ┌──────────────────┐    ┌──────────────────┐            │
│  │  SVID Validator  │───→│  py-spiffe lib   │            │
│  └──────────────────┘    └──────────────────┘            │
│           │                                                │
│           ↓                                                │
│  ┌──────────────────┐    ┌──────────────────┐            │
│  │  Agent Catalog   │───→│  Authorization   │            │
│  │  (agents.json)   │    │     Engine       │            │
│  └──────────────────┘    └──────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## ✨ Features

### Backend (Python)
- ✅ **Dual SVID Support**: JWT-SVID and X.509-SVID validation
- ✅ **Multi-Scope Authorization**: Request multiple permissions in one call
- ✅ **Agent Catalog**: JSON-based registry of agents with scopes
- ✅ **Scope Attenuation Detection**: Identifies when subset of scopes is requested
- ✅ **REST API**: FastAPI with automatic OpenAPI docs
- ✅ **Dev Mode**: Test without SPIRE (mock SVID validation)
- ✅ **CORS Enabled**: Works with frontend on different port

### Frontend (Next.js)
- ✅ **Interactive Testing UI**: Test authorization scenarios visually
- ✅ **Two Modes**:
  - **Direct Authorization**: Test scope checking against full agent permissions
  - **Token Attenuation**: Create restricted tokens and test privilege escalation attempts
- ✅ **Visual Feedback**: Color-coded authorized/denied scopes
- ✅ **Real-time Results**: See authorization decisions instantly
- ✅ **Dark Theme**: Cozy, developer-friendly design

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+** with pip
- **Node.js 18+** with npm
- **SPIRE** (optional - can run in dev mode without it)

### Installation

1. **Clone and install Python dependencies:**
   ```bash
   cd fun-zone
   pip install -r requirements.txt
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

### Running the Application

#### 1. Start the Backend (Terminal 1)
```bash
python3 run_dev.py
```
Backend will start on http://localhost:8001

#### 2. Start the Frontend (Terminal 2)
```bash
npm run dev
```
Frontend will start on http://localhost:3000

#### 3. Open in Browser
Navigate to: **http://localhost:3000**

Click on the **"SPIFFE Auth Service"** card to test authorization!

## 🎮 How to Use

### Direct Authorization Mode

1. Select an agent (Backend, Frontend, Analytics)
2. Choose which scopes to request
3. Click "Authorize"
4. See which scopes are granted or denied

**Example:** Backend service requesting `database:read` and `database:write` → ✅ AUTHORIZED

### Token Attenuation Mode

This demonstrates secure token restriction - creating a limited token from a full-privilege token.

#### Step 1: Create Attenuated Token
1. Select a base agent (e.g., Backend with full permissions)
2. Choose a **subset** of scopes (e.g., only `database:read` from `[read, write]`)
3. Click "Create Attenuated Token" 🔒

#### Step 2: Test Token Usage
1. Try to request scopes (including ones NOT in the attenuated token)
2. Click "Test Authorization"
3. See the result:
   - ✅ Scopes within attenuated token → AUTHORIZED
   - ❌ Scopes beyond attenuated token → DENIED

**Example:** 
- Base agent has: `database:read`, `database:write`, `cache:write`
- Create attenuated token with only: `database:read`
- Try to request: `database:read`, `database:write`
- Result: ❌ DENIED - "database:write not in attenuated token"

This shows how an attenuated token **cannot be used to escalate privileges**!

## 📁 Project Structure

```
fun-zone/
├── app/                          # Next.js frontend
│   ├── page.tsx                  # Landing page with project cards
│   ├── spiffe-authz/             
│   │   └── page.tsx              # Authorization testing UI
│   ├── layout.tsx                # App layout
│   └── globals.css               # Dark theme styles
│
├── spiffe_authz/                 # Python backend
│   ├── __init__.py
│   ├── api.py                    # FastAPI endpoints
│   ├── api_dev.py                # Dev mode API (no SPIRE)
│   ├── validator.py              # SVID validation
│   ├── catalog.py                # Agent registry loader
│   ├── authz.py                  # Authorization logic
│   └── models.py                 # Request/response schemas
│
├── config/
│   └── agents.json               # Agent definitions with scopes
│
├── run.py                        # Production backend entry point
├── run_dev.py                    # Dev mode backend entry point
├── test_without_spire.py         # Backend tests (no SPIRE needed)
├── test_api.py                   # Integration tests
├── requirements.txt              # Python dependencies
├── package.json                  # Node.js dependencies
└── README.md                     # This file
```

## 🔧 Configuration

### Agent Catalog (`config/agents.json`)

Define agents and their allowed scopes:

```json
{
  "agents": [
    {
      "spiffe_id": "spiffe://example.org/workload/backend",
      "name": "Backend Service",
      "scopes": [
        "database:read",
        "database:write",
        "cache:read",
        "cache:write",
        "api:read",
        "api:write"
      ]
    },
    {
      "spiffe_id": "spiffe://example.org/workload/frontend",
      "name": "Frontend Service",
      "scopes": [
        "api:read",
        "users:read",
        "content:read"
      ]
    }
  ]
}
```

**Scope Format:** `resource:action` (e.g., `database:read`, `api:write`)

### Environment Variables

**Backend:**
- `HOST` - Listen address (default: `0.0.0.0`)
- `PORT` - Listen port (default: `8001` for dev mode, `8000` for production)
- `LOG_LEVEL` - Logging level (default: `info`)
- `SPIFFE_ENDPOINT_SOCKET` - SPIRE Workload API socket (only needed for production mode)

**Frontend:**
- Runs on port `3000` by default (Next.js standard)

## 🧪 Testing

### Backend Tests (No SPIRE Required)

```bash
# Test catalog and authorization logic
python3 test_without_spire.py
```

### Integration Tests

```bash
# Start backend first: python3 run_dev.py
# Then run integration tests:
python3 test_api.py
```

### Manual API Testing

```bash
# Health check
curl http://localhost:8001/health

# List agents
curl http://localhost:8001/agents

# Test authorization
curl -X POST http://localhost:8001/authorize \
  -H "Content-Type: application/json" \
  -d '{
    "svid_token": "spiffe://example.org/workload/backend",
    "x509_pem": null,
    "requested_scopes": ["database:read", "database:write"]
  }'
```

## 📚 API Reference

### POST /authorize

Authorize a request based on SPIFFE ID and requested scopes.

**Request:**
```json
{
  "svid_token": "spiffe://example.org/workload/backend",
  "x509_pem": null,
  "requested_scopes": ["database:read", "cache:write"]
}
```

**Response (Success):**
```json
{
  "authorized": true,
  "spiffe_id": "spiffe://example.org/workload/backend",
  "agent_name": "Backend Service",
  "authorized_scopes": ["database:read", "cache:write"],
  "denied_scopes": [],
  "agent_scopes": ["database:read", "database:write", "cache:read", "cache:write", "api:read", "api:write"],
  "is_attenuated": true,
  "reason": "Scope attenuation: using 2 of 6 available scopes"
}
```

**Response (Denied):**
```json
{
  "authorized": false,
  "spiffe_id": "spiffe://example.org/workload/frontend",
  "agent_name": "Frontend Service",
  "authorized_scopes": ["api:read"],
  "denied_scopes": ["database:write"],
  "agent_scopes": ["api:read", "users:read", "content:read"],
  "is_attenuated": false,
  "reason": "Missing required scopes: database:write. Agent 'Frontend Service' has: ['api:read', 'users:read', 'content:read']"
}
```

### GET /agents

List all registered agents.

### GET /health

Health check endpoint.

## 🔐 Security Concepts

### Token Attenuation

**Token Attenuation** is a security pattern where you create a more restricted credential from a less restricted one:

- **Parent Token**: Has full permissions (e.g., `[read, write, delete]`)
- **Attenuated Token**: Has subset of permissions (e.g., `[read]`)
- **Security**: Attenuated token **cannot** be used to regain parent permissions

**Use Case:** A service with full database access creates an attenuated token with only read access before passing it to an untrusted component.

### Multi-Scope Authorization

Instead of checking one permission at a time, the service validates multiple scopes in a single request:

- **Atomic Decision**: ALL requested scopes must be authorized
- **Detailed Response**: Shows which scopes passed/failed
- **Efficient**: One network round-trip for multiple checks

## 🛠️ Development

### Dev Mode (No SPIRE Required)

The application includes a dev mode that mocks SVID validation:

```bash
# Backend dev mode
python3 run_dev.py

# Uses mock validator
# Just pass SPIFFE ID as the token
# Perfect for frontend development!
```

### Production Mode (Requires SPIRE)

For production use with real SPIFFE SVIDs:

1. Install and run SPIRE server and agent
2. Register workloads with SPIRE
3. Set `SPIFFE_ENDPOINT_SOCKET` environment variable
4. Run: `python3 run.py`

See [SPIRE Setup](#spire-setup-optional) below for details.

## 📦 Dependencies

### Backend
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation
- `spiffe` - SPIFFE SVID support (optional for dev mode)

### Frontend
- `next` - React framework
- `react` - UI library
- `tailwindcss` - Styling

## 🎨 UI Features

- **Dark Theme**: Easy on the eyes
- **Responsive Design**: Works on mobile and desktop
- **Live Indicators**: Shows service status
- **Color-Coded Results**: 
  - 🟢 Green = Authorized
  - 🔴 Red = Denied
  - 🔵 Blue = Attenuated
- **Checkbox Interface**: Easy scope selection
- **Quick Test Scenarios**: Pre-configured test cases

## 🐛 Troubleshooting

### Frontend shows "Failed to connect"

**Solution:** Make sure backend is running on port 8001:
```bash
python3 run_dev.py
# Should show: "Starting on 0.0.0.0:8001"
```

### Backend shows AttributeError

**Solution:** Restart backend to pick up latest code changes:
```bash
# Ctrl+C to stop, then:
python3 run_dev.py
```

### Port already in use

**Solution:** Kill existing process:
```bash
lsof -ti :8001 | xargs kill -9  # Backend
lsof -ti :3000 | xargs kill -9  # Frontend
```

## 📖 Learn More

### SPIFFE & SPIRE
- [SPIFFE Specification](https://spiffe.io/docs/latest/spiffe-specs/)
- [SPIRE Documentation](https://spiffe.io/docs/latest/spire/)
- [What is SPIFFE?](https://spiffe.io/)

### Token Attenuation
- [OAuth 2.0 Token Exchange (RFC 8693)](https://datatracker.ietf.org/doc/html/rfc8693) - Token attenuation patterns
- [Principle of Least Privilege](https://en.wikipedia.org/wiki/Principle_of_least_privilege)

## 🚀 Future Enhancements

- [ ] Wildcard scope matching (`database:*` matches `database:read`, `database:write`)
- [ ] Scope hierarchies (`write` implies `read`)
- [ ] Audit logging with export
- [ ] Prometheus metrics
- [ ] Database backend for catalog
- [ ] Real SPIRE integration demo
- [ ] mTLS between frontend and backend

## 📝 License

MIT

## 🤝 Contributing

This is a demo/learning project. Feel free to fork and experiment!

---

**Built to learn SPIFFE, token attenuation, and secure authorization patterns.**
