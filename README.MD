# DOI Handle Resolver

> A REST API for resolving Digital Object Identifier (DOI) prefixes and parsing binary Handle System records into structured JSON.

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask)](https://flask.palletsprojects.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://docker.com)
[![OpenAPI](https://img.shields.io/badge/OpenAPI-3.0.3-85EA2D?logo=swagger)](openapi.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## What It Does

The [Handle System](https://www.dona.net/handle-system) is the backbone of DOI resolution — every time you click a `doi.org` link, it routes through this protocol. This project exposes a clean REST API that:

1. **Parses `HS_SITE` binary records** — Decodes raw hexadecimal Handle data into structured JSON (protocol version, server IPs, ports, attributes)
2. **Resolves DOI prefixes** — Queries `hdl.handle.net`, follows `HS_SERV` redirect chains recursively, and returns the final service configuration
3. **Detects loops & limits hops** — Prevents infinite redirect chains with visited-set tracking and a configurable hop limit

---

## Quick Start

### Option A: Python

```bash
# Clone & install
git clone https://github.com/nurazreik/doi-handle-resolver.git
cd doi-handle-resolver
pip install -r requirements.txt

# Start the API (port 5000)
python app.py

# Start the UI in a new terminal (port 5001)
cd ui
python app_ui.py
```

### Option B: Docker Compose

```bash
docker-compose up --build
```

| Service | URL |
|---------|-----|
| API | http://localhost:5000 |
| Web UI | http://localhost:5001 |

---

## API Reference

Full specification available in [`openapi.yaml`](openapi.yaml) — import it directly into Swagger UI or Postman.

### `POST /siteinfostring`

Parse a raw HS_SITE hex string into structured JSON.

```bash
curl -X POST http://localhost:5000/siteinfostring \
  -H "Content-Type: application/json" \
  -d '{"hs_site": "0001020B..."}'
```

<details>
<summary><strong>Example Response</strong></summary>

```json
{
  "protokollversionsnummer": "2.11",
  "instanztyp": "Primary",
  "ip_adressen": {
    "ipv4": ["148.187.149.210"],
    "ipv6": []
  },
  "attribute": {
    "desc": ""
  },
  "ports": [
    { "protokoll": "TCP", "port": 2641 },
    { "protokoll": "HTTP", "port": 8000 }
  ]
}
```

</details>

### `GET /<prefix>`

Resolve a DOI prefix by following the Handle System chain.

```bash
curl http://localhost:5000/21.11125
```

<details>
<summary><strong>Example Response</strong></summary>

```json
{
  "prefix": "21.11125",
  "results": [
    {
      "protokollversionsnummer": "2.11",
      "instanztyp": "Mirror",
      "ip_adressen": {
        "ipv4": ["148.187.149.210"],
        "ipv6": []
      },
      "ports": [
        { "protokoll": "TCP", "port": 2641 },
        { "protokoll": "HTTP", "port": 8000 }
      ]
    }
  ],
  "hs_serv": {
    "followed": false,
    "hops": 0
  }
}
```

</details>

---

## Architecture

```
┌─────────────┐       ┌──────────────────┐       ┌──────────────────┐
│   Web UI    │──────▶│   Flask API      │──────▶│  hdl.handle.net  │
│  (port 5001)│       │  (port 5000)     │       │  (external)      │
└─────────────┘       └──────┬───────────┘       └──────────────────┘
                             │
                      ┌──────▼───────────┐
                      │  handle_parser   │
                      │  (binary parser) │
                      └──────────────────┘
```

| Component | File | Responsibility |
|-----------|------|----------------|
| **API Server** | `app.py` | REST endpoints, prefix resolution with recursive HS_SERV following |
| **Binary Parser** | `handle_parser.py` | Low-level `struct` unpacking of HS_SITE binary format |
| **Web UI** | `ui/app_ui.py` | Form-based frontend for interactive use |
| **API Spec** | `openapi.yaml` | OpenAPI 3.0.3 documentation |

---

## Project Structure

```
doi-handle-resolver/
├── app.py                # REST API — endpoints & prefix resolution logic
├── handle_parser.py      # Binary HS_SITE parser (struct-based)
├── openapi.yaml          # OpenAPI 3.0.3 specification
├── requirements.txt      # Pinned Python dependencies
├── Dockerfile            # API container image
├── docker-compose.yml    # Multi-service orchestration
├── LICENSE               # MIT License
└── ui/
    ├── app_ui.py         # UI Flask server
    ├── Dockerfile        # UI container image
    ├── static/
    │   └── style.css
    └── templates/
        └── index.html
```

---

## Technical Highlights

- **Binary protocol parsing** — Decodes Handle System wire format using Python's `struct` module with big-endian byte order, extracting variable-length fields (attributes, public keys, interfaces) via offset tracking
- **Recursive resolution** — Follows `HS_SERV` redirects with loop detection (visited-set) and a 20-hop safety limit, returning the full hop count
- **Dual-stack IP support** — Correctly identifies IPv4-mapped IPv6 addresses (`::ffff:x.x.x.x`) and pure IPv6 from the 16-byte address field
- **Containerized deployment** — Docker Compose with internal bridge networking; UI discovers the API via `API_BASE_URL` environment variable
- **OpenAPI documented** — Complete schema definitions with examples for all endpoints and error responses

---

## Built With

| Tool | Purpose |
|------|---------|
| [Flask](https://flask.palletsprojects.com/) | Web framework for REST API & UI |
| [Requests](https://docs.python-requests.org/) | HTTP client for Handle System queries |
| [Docker](https://www.docker.com/) | Containerization & multi-service deployment |
| [OpenAPI 3.0](https://www.openapis.org/) | API specification & documentation |

---

## License

This project is licensed under the [MIT License](LICENSE).

---

**Author:** Nur Azreik
