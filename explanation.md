# CHESSALGO - AI Variant Game (Group Project Documentation)

This document breaks down the underlying architecture, logic flow, and algorithms driving the "CHESSALGO" web application. The codebase has been logically divided into four distinct member roles to facilitate a structured presentation.

---

## 👨‍💻 Member 1: Core Game Engine & Backend Server
**Responsibilities:** Backend Architecture, Board Tracking, Rules Validation, and API Routing.
**Key Files:** `app.py`, `game_logic.py`

### How it Works:
Member 1 is responsible for the fundamental physics and rules of the game variant. The game is served using a lightweight Python **Flask** server (`app.py`), which bridges the gap between the Javascript frontend and Python AI engine.

1. **State Management:** The `GameState` class represents the 8x8 mathematical grid. It tracks the exact coordinates of every piece.
2. **Move Validation:** 
   - **User King (♔):** Permitted to move 1 step in 8 directions (horizontal, vertical, diagonal).
   - **User Boat/Rook (♖):** Permitted to slide infinitely in horizontal or vertical lines until blocked.
   - **AI King (♚):** Operates under standard King rules but is controlled autonomously.
3. **Point System Calculations:** Member 1 manages the point ledger. The player starts with an arbitrary `1000 points`:
   - Every **King** step inherently costs `-10 pts`.
   - Every **Boat** step inherently costs `-20 pts`.
   - Catching the AI's King yields a `+100` bonus and triggers a victory.
   - Allowing the AI to touch your King results in `-100` penalty and triggers a defeat.

---

## 🎨 Member 2: Frontend Interface & UI/UX Design
**Responsibilities:** DOM Manipulation, HTML Layout, CSS Theming, and Event Driven Programming.
**Key Files:** `templates/index.html`, `static/style.css`, `static/script.js` (DOM portions)

### How it Works:
Member 2 built the visual "Chess.com inspired" interface allowing humans to play against the AI engine seamlessly.

1. **Screen Flow:** Uses Javascript DOM manipulation (`this.switchScreen`) to swap between 4 modular screens (Username Setup -> Rules/Difficulty -> Active Game -> Analytics Viewer) smoothly without reloading the page.
2. **Dynamic Rendering (`script.js`):** The 8x8 Javascript array maps exactly to the DOM elements. When a player clicks a piece, the engine calculates valid mathematical coordinates and injects CSS highlight classes (`.highlight`, `.valid-move`) onto the specific HTML `div` blocks.
3. **Execution Loop:** When a valid tile is selected, `this.executeMove()` geometrically shifts the `piece` object from the start `[r][c]` to the end `[er][ec]`, deducts the localized points, appends `-10 pts` or `-20 pts` to the visual Move Log, and immediately shifts the `this.turn` object to 'ai'—triggering Member 3's backend calculations.

---

## 🧠 Member 3: Artificial Intelligence & Search Algorithms
**Responsibilities:** Decision Trees, Minimax Algorithm, Alpha-Beta Pruning, and Positional Heuristics.
**Key Files:** `ai.py` (Algorithms)

### How it Works:
Member 3 provides the algorithmic "brains" to the AI opponent so it can actually defend itself against the player across 3 difficulty tiers.

1. **Random Agent (Easy):** Uses Python's `random.choice()` wrapper to blindly pick a legal move without any forecasting.
2. **Minimax Heuristic Evaluation (Medium):** 
   - The AI plays out the physical game `N` turns into the hypothetical future. 
   - Since the goal of the AI is to survive, it evaluates every simulated board natively.
   - **Score Evaluation Math:** 
     * **Win/Loss triggers:** Native ±99999 points.
     * **Boat Avoidance:** AI calculates the geometric Manhattan Distance (`abs(x1-x2) + abs(y1-y2)`) between itself and the Boat. The further away it is, the higher the score (`distance * 10`).
     * **Safety Priority:** If the AI destroys the Boat, it immediately grants itself `+5000` weight as a massive psychological victory.
3. **Alpha-Beta Pruning (Hard):** To simulate deeper futures without crashing the computer computationally, it tracks `alpha` (minimum guaranteed score) and `beta` (maximum guaranteed score). If it calculates that a specific path is mathematically worse than a route it already discovered (`beta <= alpha`), it completely ignores computing the rest of the branch (Pruning), saving massive time.

---

## 📊 Member 4: Explainable AI (XAI) & Analytics Visualization
**Responsibilities:** Interaction Analytics, History Arrays, and Vis.js Network Graphs
**Key Files:** `static/script.js` (Graph Logic), `ai.py` (AIStats)

### How it Works:
Member 4 acts as the "Teacher" of the application. Complex mathematical trees are notoriously impossible for humans to read, so this role converts backend simulated data into physical visual UI elements.

1. **Memory Tracking (`AIStats`):** Whenever Member 3 calculates a Minimax tree branch, Member 4 immediately assigns it an ID, stamps a label `("Score: 50")`, and generates an Edge bridging it.
2. **Pruning Identification:** If the Alpha-Beta algorithm skips a tree branch, Member 4 flags the specific visual edge as `is_pruned=True`.
3. **Frontend Graph Viewer:** When the game ends, the specific `vis.js` engine loops over the JSON memory arrays.  
4. **Graph Explanations (How to read the map!):**
   - **Root Node (Yellow):** The physical present moment.
   - **Max / Min Nodes (White):** The hypothetical future moves branching out.
   - **Chosen Move (Green):** The mathematically highest-scoring path the AI ultimately decided to take.
   - **Red Dotted Lines (PRUNED!):** Pathways the AI physically refused to calculate because it mathematically calculated it was a trap or a sub-optimal route! 
   - **Scrollbar Interaction:** Custom logic strips the canvas constraints and expands the graph to an absolute minimum of `4000x3000` pixels, providing massive vertical HTML scrollbars so the class can explore the massive trees without clipping or shrinking text!
