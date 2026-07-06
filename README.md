# Chess Opening Explorer & Analyzer

A Python-based desktop application built to assist chess players in exploring opening lines, analyzing positions with the Stockfish chess engine, and querying historical statistics from Lichess.

![Application Preview](assets/example.png)

## Features

* **Interactive Chess Board:** Complete move validation, legal move highlighting, and pawn promotion handling built on top of the `python-chess` library.
* **Engine Integration:** Non-blocking, real-time position evaluation using the Stockfish engine via the UCI protocol.
* **Lichess Database Access:** Asynchronous querying of Lichess masters and online games database to show statistics for current opening moves.
* **Smart UI Components:** Real-time evaluation bars, move history tracking, and support for loading custom FEN positions or PGN files directly from the clipboard.

## Architecture & Technical Highlights

* **Multithreading:** Network operations (Lichess REST API requests) and heavy computations (Stockfish calculations) run on separate daemon threads to keep the Pygame UI running smoothly at 60 FPS.
* **Subprocess Management:** Communicates directly with the Stockfish executable using `stdin`/`stdout` through Python’s `subprocess` module.
* **Caching Layer:** Implements a basic in-memory caching mechanism in the database class to store API responses and avoid redundant network requests.

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/BartiX259/chess-opening-explorer.git
   cd chess-opening-explorer
   ```

2. **Install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Stockfish (Optional):**
   * Download the Stockfish binary for your operating system.
   * Update the Stockfish executable path in `main.py`:
     ```python
     stockfish = Stockfish("path/to/your/stockfish")
     ```

4. **Configure the Opening Database (Optional):**
   * Create a personal Lichess API token (no scopes or permissions are required):
     [Generate Lichess Token](https://lichess.org/account/oauth/token/create?description=Chess+Opening+Explorer)
   * Paste the token into `key.txt`.

5. **Run the application:**
   ```bash
   python main.py
   ```

## Technologies Used

* **Language:** Python
* **Graphics & UI:** Pygame
* **Chess Logic:** python-chess
* **HTTP Client:** requests
* **Engine Communication:** UCI protocol via Python subprocess

