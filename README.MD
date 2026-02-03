# EigeneAPI - Digital Object Identifier (DOI) Resolution Service

This project implements a custom API for resolving and parsing Digital Object Identifier (DOI) records, specifically focusing on `HS_SITE` and `HS_SERV` data types within the Handle System. It includes a core API built with Flask, a parsing module for binary Handle data, and a separate user interface for easy interaction.

## Project Structure

The project is organized as follows:

```text
EigeneAPI/
├── app.py              # Main API application (Flask) handling endpoints
├── Aufgabe1.py         # Core logic for parsing HS_SITE binary data
├── openapi.yaml        # OpenAPI 3.0.3 documentation for the API
├── README.MD           # Project documentation
├── LICENSE             # MIT License file
├── requirements.txt    # Python dependencies
└── ui/                 # Separate UI Application
    ├── app_ui.py       # Flask app serving the frontend
    ├── static/
    │   └── style.css   # CSS styles for the UI
    └── templates/
        └── index.html  # HTML template for the UI

```

## Prerequisites

* Python 3.8+
* `pip` (Python Package Manager)

## Installation

1. **Unzip the project:**
Extract the `EigeneAPI.zip` file to your desired location.
2. **Install dependencies:**
Navigate to the root directory `EigeneAPI/` and run:
```bash
pip install -r requirements.txt

```


*(Note: If you haven't created the requirements file yet, the primary libraries needed are `Flask` and `requests`)*

## Usage

You need to run two separate processes: one for the API backend and one for the UI frontend.

### 1. Start the API Backend

Open a terminal in the `EigeneAPI/` directory and run:

```bash
python app.py

```

* The API will start at `http://127.0.0.1:5000`.
* It provides the core resolution logic (`/siteinfostring` and `/<prefix>`).

### 2. Start the User Interface

Open a **new** terminal window, navigate to the `EigeneAPI/ui/` directory, and run:

```bash
python app_ui.py

```

* The UI will start at `http://127.0.0.1:5001`.
* Open this URL in your web browser to use the graphical interface.

## Features

### Part I: HS_SITE Parsing

* **Endpoint:** `POST /siteinfostring`
* **Functionality:** Accepts a raw hexadecimal string of an `HS_SITE` value and parses it into a readable JSON format.
* **Extracts:**
* Protocol Version
* Instance Type (Primary, Mirror, Multiprimary)
* IP Addresses (IPv4 & IPv6)
* Public Keys & Attributes
* Service Interfaces (Ports & Protocols)



### Part II: Prefix Resolution & Recursion

* **Endpoint:** `GET /<prefix>`
* **Functionality:** Resolves a DOI prefix (e.g., `21.11125`) by querying `hdl.handle.net`.
* **Logic:**
* Fetches the handle record.
* Filters for `HS_SITE` values and parses them using the logic from Part I.
* **Recursion:** If an `HS_SERV` value is found (indicating a redirect), it recursively follows the reference until an `HS_SITE` record is found or a loop is detected.
* Returns the final service information and the number of hops taken.



### Part III: Documentation & UI

* **OpenAPI Spec:** A full `openapi.yaml` file is included for import into tools like Swagger UI or Postman.
* **Web UI:** A clean, form-based interface allows users to:
* Paste hex strings for instant parsing.
* Enter prefixes to see full resolution details.
* View formatted JSON results and error messages.



## License

This project is licensed under the MIT License - see the `LICENSE` file for details.

**Author:** Nur Azreik
**Course:** Anwendung und Implementierung von WebAPIs (WS25/26) (B.Inf.1803, 5C)
