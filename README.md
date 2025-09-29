# WARNING

Although I have tested this, its a lot of AI slop that I dont really recommend for production use. 
Do whatever you want with this information. 

# Amazon Affiliate Link Remover

This Python script processes any provided text blob, extracts URLs (specifically targeting Amazon affiliate links), resolves them to their final, non-affiliate destination, and outputs the results to a CSV file for review and replacement.

The script uses asynchronous requests to efficiently resolve multiple links concurrently.

## Features

*   Extracts all URLs from the input text.
*   Resolves redirects to find the final, clean destination URL.
*   Includes a contextual snippet from the original text next to each link.
*   Maintains the original order of links in the final output.
*   Saves all collected data into a clean CSV file (`resolved_travel_links.csv`).

## Prerequisites

*   Python 3.7+

## Setup (Recommended)

It is highly recommended to use a Python Virtual Environment (`venv`) to manage dependencies separately.

1.  **Create the Virtual Environment:**
    Run this command in your project directory:
    ```bash
    python -m venv venv
    ```

2.  **Activate the Virtual Environment:**

    *   **On macOS/Linux:**
        ```bash
        source venv/bin/activate
        ```
    *   **On Windows (Command Prompt):**
        ```bash
        venv\Scripts\activate.bat
        ```
    *   **On Windows (PowerShell):**
        ```bash
        venv\Scripts\Activate.ps1
        ```
    *(Your terminal prompt should now show `(venv)`)*

3.  **Install Dependencies:**
    Once the environment is active, install the required libraries:
    ```bash
    pip install aiohttp pandas
    ```

## Usage

The script currently uses a hardcoded text variable (`TEXT`). To use it with new text, you must replace the contents of the `TEXT` variable at the top of the Python file with your new input.

Run the script from your terminal (while the `venv` is active):

```bash
python link_resolver.py