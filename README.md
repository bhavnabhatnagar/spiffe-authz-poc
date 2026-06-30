# SPIFFE SVID Authorization Service

A Python REST service that validates SPIFFE JWT and X.509 SVIDs, checks SPIFFE IDs against a catalog of registered agents, and returns authorization decisions based on requested resource:action scopes.

## Features

- ✅ **Dual SVID Support**: Validates both JWT-SVID and X.509-SVID tokens
- ✅ **Workload API Integration**: Connects to SPIRE agent for trust bundle validation
- ✅ **Agent Catalog**: JSON-based registry of agents with allowed scopes
- ✅ **REST API**: FastAPI-based endpoint with automatic OpenAPI documentation
- ✅ **Resource:Action Scopes**: Fine-grained authorization with `resource:action` format
- ✅ **Production Ready**: Proper error handling, logging, and health checks

## Architecture

```
Client (with SVID) → POST /authorize → FastAPI Service
                                          ↓
                                    SVID Validator
                                          ↓
                                    py-spiffe library
                                          ↓
                              SPIRE Workload API (trust bundles)
                                          ↓
                                    Agent Catalog (JSON)
                                          ↓
                              Authorization Engine
                                          ↓
                                    Decision (allow/deny)
```

## Prerequisites

### 1. SPIRE Setup

You need a running SPIRE agent with the Workload API accessible. Follow the [SPIRE Quickstart](https://spiffe.io/docs/latest/try/getting-started-linux-macos-x509/) to set up SPIRE locally.

**Quick SPIRE setup:**

**Option 1: Using Homebrew (recommended for macOS)**

```bash
# Install SPIRE
# SPIRE binaries will be available at /opt/homebrew/bin/ or /usr/local/bin/
spire-server --version
spire-agent --version
```

**Option 2: Manual download (macOS)**

```bash
# Download SPIRE for macOS
curl -L -o spire.tar.gz https://github.com/spiffe/spire/releases/download/v1.10.0/spire-1.10.0-darwin-amd64.tar.gz
tar xzf spire.tar.gz
cd spire-1.10.0/

# Start SPIRE server
./bin/spire-server run -config conf/server/server.conf &

# Start SPIRE agent (in another terminal or background)
./bin/spire-agent run -config conf/agent/agent.conf &

# Wait a few seconds for services to start, then register workloads
sleep 5

# Get your user ID
USER_ID=$(id -u)

# Register some workloads
./bin/spire-server entry create \
  -spiffeID spiffe://example.org/workload/backend \
  -parentID spiffe://example.org/spire/agent/x509pop/$(hostname) \
  -selector unix:uid:$USER_ID

./bin/spire-server entry create \
  -spiffeID spiffe://example.org/workload/frontend \
  -parentID spiffe://example.org/spire/agent/x509pop/$(hostname) \
  -selector unix:uid:$USER_ID

# Verify registrations
./bin/spire-server entry show
```

**Option 3: Manual download (Linux)**

```bash
# Download SPIRE for Linux
curl -L -o spire.tar.gz https://github.com/spiffe/spire/releases/download/v1.10.0/spire-1.10.0-linux-amd64-musl.tar.gz
tar xzf spire.tar.gz
cd spire-1.10.0/

# Follow the same steps as macOS above
```

### 2. Python Environment

- Python 3.9 or later
- pip or uv for package management

## Installation

### 1. Clone and Install Dependencies

```bash
cd fun-zone
pip install -r requirements.txt
```

Or using `uv`:

```bash
uv pip install -r requirements.txt
```

### 2. Configure the Agent Catalog

Edit `config/agents.json` to register your agents with their allowed scopes:

```json
{
  "agents": [
    {
      "spiffe_id": "spiffe://example.org/workload/backend",
      "name": "Backend Service",
      "scopes": ["database:read", "database:write", "cache:write"]
    }
  ]
}
```

### 3. Set Environment Variables

```bash
# Point to your SPIRE agent's Workload API socket
export SPIFFE_ENDPOINT_SOCKET=unix:///tmp/spire-agent/public/api.sock

# Optional: Configure service listen address
export HOST=0.0.0.0
export PORT=8000
export LOG_LEVEL=info
```

## Running the Service

### Start the server

```bash
python run.py
```

The service will start on `http://localhost:8000` by default.

### Verify it's running

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"healthy","service":"spiffe-authz"}
```

### View API documentation

Open your browser to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Usage

### Authorization Request Format

**POST** `/authorize`

```json
{
  "svid_token": "eyJhbGciOiJSUzI1NiIs...",  // JWT-SVID (or use x509_pem)
  "x509_pem": null,                         // X.509 cert (or use svid_token)
  "requested_scope": "database:read"
}
```

### Example: Authorize with JWT-SVID

First, get a JWT-SVID from SPIRE:

```bash
# Fetch JWT-SVID (run as the workload user)
JWT_TOKEN=$(./spire-*/bin/spire-agent api fetch jwt \
  -audience spiffe-authz-service \
  -socketPath /tmp/spire-agent/public/api.sock)
```

Then make an authorization request:

```bash
curl -X POST http://localhost:8000/authorize \
  -H "Content-Type: application/json" \
  -d '{
    "svid_token": "'$JWT_TOKEN'",
    "x509_pem": null,
    "requested_scope": "database:read"
  }'
```

### Successful Response (Authorized)

```json
{
  "authorized": true,
  "spiffe_id": "spiffe://example.org/workload/backend",
  "agent_name": "Backend Service",
  "matched_scope": "database:read",
  "reason": null
}
```

### Denied Response

```json
{
  "authorized": false,
  "spiffe_id": "spiffe://example.org/workload/frontend",
  "agent_name": "Frontend Service",
  "matched_scope": null,
  "reason": "Scope 'database:write' not in allowed scopes. Agent 'Frontend Service' has: ['api:read', 'users:read', 'content:read']"
}
```

### Error Responses

- **400 Bad Request**: Invalid request (missing SVID, both provided, invalid scope format)
- **401 Unauthorized**: SVID validation failed (expired, bad signature, untrusted)
- **404 Not Found**: SPIFFE ID not in catalog
- **500 Internal Server Error**: Service error (catalog load failure, API unreachable)

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check endpoint |
| `/authorize` | POST | Authorize a request based on SVID and scope |
| `/agents` | GET | List all registered agents (admin/debug) |

## Testing Without SPIRE

For development/testing without a full SPIRE setup, you can mock the SVID sources:

```python
from spiffe_authz.catalog import AgentCatalog
from spiffe_authz.authz import AuthorizationEngine

# Load catalog
catalog = AgentCatalog("config/agents.json")

# Make a decision
authz = AuthorizationEngine(catalog)
decision = authz.authorize(
    spiffe_id="spiffe://example.org/workload/backend",
    requested_scope="database:read"
)

print(decision)
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SPIFFE_ENDPOINT_SOCKET` | `unix:///tmp/spire-agent/public/api.sock` | SPIRE Workload API socket path |
| `HOST` | `0.0.0.0` | Service listen address |
| `PORT` | `8000` | Service listen port |
| `LOG_LEVEL` | `info` | Logging level (debug, info, warning, error) |
| `RELOAD` | `false` | Enable auto-reload for development |

### Agent Catalog Schema

The `config/agents.json` file must follow this schema:

```json
{
  "agents": [
    {
      "spiffe_id": "spiffe://trust-domain/path/to/workload",
      "name": "Human-Readable Name",
      "scopes": ["resource:action", "another:scope"]
    }
  ]
}
```

**Scope Format**: `resource:action` (e.g., `database:read`, `api:write`, `users:delete`)

## Project Structure

```
fun-zone/
├── spiffe_authz/           # Main package
│   ├── __init__.py
│   ├── api.py              # FastAPI REST endpoints
│   ├── validator.py        # SVID validation (JWT + X.509)
│   ├── catalog.py          # Agent catalog loader
│   ├── authz.py            # Authorization decision logic
│   └── models.py           # Pydantic request/response models
├── config/
│   └── agents.json         # Agent registry with scopes
├── requirements.txt        # Python dependencies
├── run.py                  # Entry point
└── README.md              # This file
```

## Security Considerations

1. **SVID Validation**: All SVIDs are validated against trust bundles from the Workload API
2. **Expiration Checks**: Both JWT and X.509 SVIDs are checked for expiration
3. **Signature Verification**: Cryptographic signatures are verified before accepting any SVID
4. **Fail-Fast**: Service will not start if Workload API is unreachable
5. **Audit Logging**: All authorization decisions are logged with SPIFFE ID and scope

## Troubleshooting

### "Failed to fetch JWKS bundle" or "Workload API unavailable"

**Problem**: Service cannot connect to SPIRE Workload API

**Solutions**:
- Verify SPIRE agent is running: `ps aux | grep spire-agent`
- Check socket path: `ls -l /tmp/spire-agent/public/api.sock`
- Ensure `SPIFFE_ENDPOINT_SOCKET` environment variable is set correctly
- Check SPIRE agent logs for errors

### "SPIFFE ID not found in agent catalog"

**Problem**: The SVID's SPIFFE ID isn't registered in `config/agents.json`

**Solutions**:
- Add the SPIFFE ID to `config/agents.json`
- Verify the SPIFFE ID matches exactly (case-sensitive)
- Check SPIRE server entries: `./bin/spire-server entry show`

### "Scope not in allowed scopes"

**Problem**: The agent exists but doesn't have permission for the requested scope

**Solutions**:
- Add the required scope to the agent's `scopes` array in `config/agents.json`
- Verify scope format is `resource:action`
- Restart the service to reload the catalog

## Development

### Run in development mode with auto-reload

```bash
export RELOAD=true
export LOG_LEVEL=debug
python run.py
```

### Run tests (requires pytest)

```bash
pip install pytest pytest-asyncio
pytest tests/
```

## Future Enhancements

- [ ] Wildcard scope matching (`database:*`)
- [ ] Scope hierarchies (write implies read)
- [ ] Audit log export (JSON, CSV)
- [ ] Prometheus metrics endpoint
- [ ] Database backend for catalog
- [ ] Admin API for dynamic agent management
- [ ] mTLS support for the service itself
- [ ] Rate limiting per SPIFFE ID

## License

MIT

## References

- [SPIFFE Specification](https://spiffe.io/docs/latest/spiffe-specs/)
- [SPIRE Documentation](https://spiffe.io/docs/latest/spire/)
- [py-spiffe Library](https://github.com/HewlettPackard/py-spiffe)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
