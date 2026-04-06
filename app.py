# app.py
import os
from flask import Flask, render_template, request, jsonify
from game_logic import GameState
from ai import get_random_move, get_minimax_move, get_alphabeta_move

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get_ai_move', methods=['POST'])
def get_ai_move():
    """
    Endpoint for AI turn. Receives current board state and returns AI move + visualization data.
    """
    data = request.json
    state_data = data.get('state')
    level = data.get('level', 'Easy')

    # Restore game state
    state = GameState.deserialize(state_data)

    # Select AI algorithm
    if level == 'Easy':
        move, stats = get_random_move(state)
    elif level == 'Medium':
        move, stats = get_minimax_move(state, max_depth=2)
    elif level == 'Hard':
        move, stats = get_alphabeta_move(state, max_depth=3)
    else:
        move, stats = get_random_move(state)

    if move:
        return jsonify({
            "success": True,
            "start": move[0],
            "end": move[1],
            "stats": {
                "nodes_explored": stats.nodes_explored,
                "pruned_branches": stats.pruned_branches,
                "evaluations": stats.evaluated_moves
            },
            "tree": {
                "nodes": stats.nodes,
                "edges": stats.edges
            }
        })
    else:
        return jsonify({
            "success": False,
            "message": "No moves available"
        })


# Important for deployment
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)