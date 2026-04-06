# ♚ CHESSALGO — Explainable AI Chess Variant Engine

> Play chess against a mathematical AI engine powered by **Minimax** and **Alpha-Beta Pruning**, then watch *exactly* why it made every decision through an interactive visual node tree.

---

## 📖 Overview

CHESSALGO is an educational, custom chess-variant web application designed to demonstrate the inner workings of AI search algorithms. Instead of a traditional opponent, humans play against a deterministic AI engine. The hallmark feature is the **Explainable AI (XAI) Canvas** — an interactive, massive visual decision tree generated after every match.

---

## ✨ Features

| Feature | Description |
|---|---|
| ♚ Custom Chess Variant | Control a King (♔) and a Boat/Rook (♖) and hunt down the AI's autonomous King (♚) |
| 🎯 Difficulty Tiers | Easy (Random), Medium (Minimax), Hard (Alpha-Beta Pruning) |
| 📊 Explainable AI Canvas | Interactive Vis.js decision trees with highlighted pruned branches |
| 💰 Dynamic Ledger | King move = −10 pts, Boat move = −20 pts — risk vs. reward mechanic |

---

## 🏆 Difficulty Tiers

| Tier | Engine | Description |
|---|---|---|
| 🟢 Easy | Random Agent | AI selects moves at random |
| 🟡 Medium | Pure Minimax | Recursively calculates all future game states |
| 🔴 Hard | Alpha-Beta Pruning | Optimized engine that discards inferior branches |

---

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask (RESTful API)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Visualization:** Vis.js Network Library

---

## 🚀 Installation

**Prerequisites:** Python 3 installed on your system.

**Step 1 — Install Flask:**

    pip install Flask

**Step 2 — Run the server:**

    python app.py

**Step 3 — Open in browser:**

    http://localhost:5000

---

## 🗂️ Project Structure

    chessalgo/
    ├── app.py            # Flask server & route handlers
    ├── game_logic.py     # Board state, move validation, scoring
    ├── ai.py             # Minimax & Alpha-Beta Pruning engine
    └── static/
        ├── index.html    # Main game interface
        ├── style.css     # Dark glass-inspired UI theme
        └── script.js     # DOM handlers & XAI Vis.js rendering

---

## 👥 Architecture

### 1. Core Game Engine — `app.py`, `game_logic.py`
Fundamental board physics, state matrices, move validation rules, and scoring penalties calculated independently of the frontend.

### 2. Frontend Interface — `index.html`, `style.css`, `script.js`
Glass-inspired dark mode chess board with seamless screen transitions and CSS geometric tile highlighting.

### 3. AI Search Algorithms — `ai.py`
Recursive MiniMax engine with simulated board clones. Alpha/Beta bounds management to prune mathematically inferior branches.

### 4. Explainable AI Visualizer — `script.js`, `AIStats`
Intercepts recursive traces from algorithm runs and renders them onto a **4000×3000** native-scrollable Vis.js canvas. Color-codes root decisions, chosen paths, and pruned branches.

---

## 🤖 How the AI Works

### Minimax (Medium)
Simulates all possible future game states recursively. The AI maximizes its own score while assuming the human always plays optimally against it.

### Alpha-Beta Pruning (Hard)
An optimization over Minimax. Maintains two bounds — **alpha** (maximizer's best guarantee) and **beta** (minimizer's best guarantee). Branches proven inferior are pruned entirely, saving computation without affecting outcome quality.

### XAI Decision Tree

| Node Type | Meaning |
|---|---|
| 🔵 Root Node | Starting state from which all futures are evaluated |
| 🟢 Chosen Path | The sequence of moves selected as optimal |
| 🔴 Pruned Branches | Sub-trees discarded by Alpha-Beta — labeled `(PRUNED!)` |
| ⚪ Leaf Nodes | Terminal states with final heuristic evaluation scores |

---

## 💰 Scoring

Every player move deducts points, encouraging economic play:

- **King move** → −10 points
- **Boat (Rook) move** → −20 points

Minimize moves. Maximize aggression. Outsmart the algorithm.

---

## 📄 License

This project is open for educational use.
