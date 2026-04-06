# ai.py
import random
import math

# TEACHING MODE CONSTANT - How many branches max to draw per node to avoid thousands of nodes
MAX_VISUAL_BRANCHES = 2

class AIStats:
    """Helper class to track and return AI thinking process and Tree Data to the frontend"""
    def __init__(self):
        self.evaluated_moves = []
        self.nodes_explored = 0
        self.pruned_branches = 0
        self.chosen_move = None
        self.nodes = []
        self.edges = []
        self.node_counter = 0

    def add_node(self, label, title=None, group="normal"):
        node_id = self.node_counter
        node = {"id": node_id, "label": str(label), "group": group, "shape": "box"}
        if title: node["title"] = title
        self.nodes.append(node)
        self.node_counter += 1
        return node_id
        
    def add_edge(self, from_id, to_id, label=None, is_pruned=False):
        edge = {"from": from_id, "to": to_id, "arrows": "to"}
        if label: edge["label"] = label
        if is_pruned: 
            edge["dashes"] = True
            edge["color"] = {"color": "#ff6b6b"}
        self.edges.append(edge)
        
    def update_node_label(self, node_id, new_label):
        for n in self.nodes:
            if n["id"] == node_id:
                n["label"] = str(new_label)
                break

def format_move(move):
    return f"({move[0][0]},{move[0][1]}) \u2192 ({move[1][0]},{move[1][1]})"

def evaluate_position(state):
    if state.winner == 'ai': return 99999
    if state.winner == 'user': return -99999
    
    ai_k = None
    user_k = None
    user_b = None
    
    for r in range(8):
        for c in range(8):
            p = state.board[r][c]
            if p:
                if p.char_type == 'k': ai_k = (r,c)
                elif p.char_type == 'K': user_k = (r,c)
                elif p.char_type == 'B': user_b = (r,c)
                
    score = 0
    if not user_b: score += 5000
    if ai_k and user_b:
        dist = abs(ai_k[0] - user_b[0]) + abs(ai_k[1] - user_b[1])
        score += (dist * 10)
    if ai_k and user_k:
        dist = abs(ai_k[0] - user_k[0]) + abs(ai_k[1] - user_k[1])
        score += (dist * 5)
    return score

# --- LEVEL 1: RANDOM ---
def get_random_move(state):
    moves = state.get_all_moves('ai')
    if not moves: return None, None
    stats = AIStats()
    move = random.choice(moves)
    stats.chosen_move = move
    stats.nodes_explored = 1
    
    root_id = stats.add_node("Random Selected")
    child_id = stats.add_node(format_move(move), group="chosen")
    stats.add_edge(root_id, child_id)
    
    return move, stats

# --- LEVEL 2: MINIMAX (TEACHER MODE) ---
def get_minimax_move(state, max_depth=2):
    stats = AIStats()
    best_eval = -math.inf
    best_moves = []
    
    root_id = stats.add_node("Root (MAX)", group="root")
    
    available_moves = state.get_all_moves('ai')
    branches_drawn = 0
    
    for move in available_moves:
        sim = state.clone()
        sim.make_move(move[0], move[1])
        
        move_str = format_move(move)
        
        # Decide if we visually draw this branch to prevent massive blobs
        draw_graph = (branches_drawn < MAX_VISUAL_BRANCHES)
        
        if draw_graph:
            child_id = stats.add_node(f"Min\n({move_str})")
            stats.add_edge(root_id, child_id, label=move_str)
            branches_drawn += 1
        else:
            child_id = None
        
        eval_score = minimax_search(sim, max_depth - 1, False, stats, child_id, draw_graph)
        
        if draw_graph:
            stats.update_node_label(child_id, f"Score: {eval_score}\n({move_str})")
            
        stats.evaluated_moves.append({"move": move_str, "score": eval_score})
        
        if eval_score > best_eval:
            best_eval = eval_score
            best_moves = [move]
        elif eval_score == best_eval:
            best_moves.append(move)
            
    # Add a dummy node indicating other branches were evaluated silently
    if len(available_moves) > MAX_VISUAL_BRANCHES:
        hidden_id = stats.add_node(f"... {len(available_moves) - MAX_VISUAL_BRANCHES} more branches evaluated silently")
        stats.add_edge(root_id, hidden_id, label="hidden", is_pruned=True)

    stats.update_node_label(root_id, f"Best Score: {best_eval}")

    if best_moves:
        move = random.choice(best_moves)
        stats.chosen_move = move
        return move, stats
    return None, None

def minimax_search(state, depth, is_maximizing, stats, parent_id, draw_graph):
    stats.nodes_explored += 1
    if depth == 0 or state.winner:
        return evaluate_position(state)
        
    branches_drawn = 0
    
    if is_maximizing:
        max_eval = -math.inf
        moves = state.get_all_moves('ai')
        for move in moves:
            sim = state.clone()
            sim.make_move(move[0], move[1])
            m_str = format_move(move)
            
            do_draw = draw_graph and (branches_drawn < MAX_VISUAL_BRANCHES)
            child_id = None
            if do_draw:
                child_id = stats.add_node("MAX Evaluates...", title=m_str)
                stats.add_edge(parent_id, child_id, label=m_str)
                branches_drawn += 1
            
            eval_score = minimax_search(sim, depth - 1, False, stats, child_id, do_draw)
            
            if do_draw:
                stats.update_node_label(child_id, f"Score: {eval_score}")
                
            max_eval = max(max_eval, eval_score)
            
        if draw_graph and len(moves) > MAX_VISUAL_BRANCHES:
            hid = stats.add_node("...", title="More branches hidden")
            stats.add_edge(parent_id, hid, is_pruned=True)
            
        return max_eval if max_eval != -math.inf else 0
    else:
        min_eval = math.inf
        moves = state.get_all_moves('user')
        for move in moves:
            sim = state.clone()
            sim.make_move(move[0], move[1])
            m_str = format_move(move)
            
            do_draw = draw_graph and (branches_drawn < MAX_VISUAL_BRANCHES)
            child_id = None
            if do_draw:
                child_id = stats.add_node("MIN Evaluates...", title=m_str)
                stats.add_edge(parent_id, child_id, label=m_str)
                branches_drawn += 1
            
            eval_score = minimax_search(sim, depth - 1, True, stats, child_id, do_draw)
            
            if do_draw:
                stats.update_node_label(child_id, f"Score: {eval_score}")
                
            min_eval = min(min_eval, eval_score)
            
        if draw_graph and len(moves) > MAX_VISUAL_BRANCHES:
            hid = stats.add_node("...", title="More branches hidden")
            stats.add_edge(parent_id, hid, is_pruned=True)
            
        return min_eval if min_eval != math.inf else 0


# --- LEVEL 3: ALPHA-BETA (TEACHER MODE) ---
def get_alphabeta_move(state, max_depth=3):
    stats = AIStats()
    best_eval = -math.inf
    best_moves = []
    alpha = -math.inf
    beta = math.inf
    
    root_id = stats.add_node("Root (MAX)", group="root", title="Initial Alpha: -inf, Beta: inf")
    
    available_moves = state.get_all_moves('ai')
    branches_drawn = 0
    
    for move in available_moves:
        sim = state.clone()
        sim.make_move(move[0], move[1])
        
        move_str = format_move(move)
        draw_graph = (branches_drawn < MAX_VISUAL_BRANCHES)
        
        if draw_graph:
            child_id = stats.add_node(f"Min\n({move_str})")
            stats.add_edge(root_id, child_id, label=move_str)
            branches_drawn += 1
        else:
            child_id = None
        
        eval_score = alphabeta_search(sim, max_depth - 1, alpha, beta, False, stats, child_id, draw_graph)
        
        if draw_graph:
            stats.update_node_label(child_id, f"Score: {eval_score}")
            
        stats.evaluated_moves.append({"move": move_str, "score": eval_score})
        
        if eval_score > best_eval:
            best_eval = eval_score
            best_moves = [move]
        elif eval_score == best_eval:
            best_moves.append(move)
            
        alpha = max(alpha, eval_score)
            
    if len(available_moves) > MAX_VISUAL_BRANCHES:
        hidden_id = stats.add_node(f"... {len(available_moves) - MAX_VISUAL_BRANCHES} more branches evaluated silently")
        stats.add_edge(root_id, hidden_id, label="hidden", is_pruned=True)

    stats.update_node_label(root_id, f"Best Score: {best_eval}")

    if best_moves:
        move = random.choice(best_moves)
        stats.chosen_move = move
        return move, stats
    return None, None

def alphabeta_search(state, depth, alpha, beta, is_maximizing, stats, parent_id, draw_graph):
    stats.nodes_explored += 1
    if depth == 0 or state.winner:
         return evaluate_position(state)
         
    branches_drawn = 0
    
    if is_maximizing:
        max_eval = -math.inf
        moves = state.get_all_moves('ai')
        for move in moves:
            sim = state.clone()
            sim.make_move(move[0], move[1])
            m_str = format_move(move)
            
            do_draw = draw_graph and (branches_drawn < MAX_VISUAL_BRANCHES)
            child_id = None
            if do_draw:
                child_id = stats.add_node(f"MAX Eval", title=f"a:{alpha} b:{beta}")
                stats.add_edge(parent_id, child_id, label=m_str)
                branches_drawn += 1
            
            eval_score = alphabeta_search(sim, depth - 1, alpha, beta, False, stats, child_id, do_draw)
            
            if do_draw:
                stats.update_node_label(child_id, str(eval_score))
            
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            
            # PRUNING HAPPENS HERE
            if beta <= alpha:
                 stats.pruned_branches += 1
                 if do_draw:
                     stats.update_node_label(child_id, f"{eval_score}\n(PRUNED!)")
                     stats.add_edge(parent_id, child_id, label="Pruned (Beta<=Alpha)", is_pruned=True)
                 break
                 
        if draw_graph and not (beta <= alpha) and len(moves) > MAX_VISUAL_BRANCHES:
            hid = stats.add_node("...")
            stats.add_edge(parent_id, hid, is_pruned=True)
            
        return max_eval if max_eval != -math.inf else 0
    else:
        min_eval = math.inf
        moves = state.get_all_moves('user')
        for move in moves:
             sim = state.clone()
             sim.make_move(move[0], move[1])
             m_str = format_move(move)
             
             do_draw = draw_graph and (branches_drawn < MAX_VISUAL_BRANCHES)
             child_id = None
             if do_draw:
                 child_id = stats.add_node(f"MIN Eval", title=f"a:{alpha} b:{beta}")
                 stats.add_edge(parent_id, child_id, label=m_str)
                 branches_drawn += 1
             
             eval_score = alphabeta_search(sim, depth - 1, alpha, beta, True, stats, child_id, do_draw)
             
             if do_draw:
                 stats.update_node_label(child_id, str(eval_score))
             
             min_eval = min(min_eval, eval_score)
             beta = min(beta, eval_score)
             
             # PRUNING HAPPENS HERE
             if beta <= alpha:
                 stats.pruned_branches += 1
                 if do_draw:
                     stats.update_node_label(child_id, f"{eval_score}\n(PRUNED!)")
                     stats.add_edge(parent_id, child_id, label="Pruned (Beta<=Alpha)", is_pruned=True)
                 break
                 
        if draw_graph and not (beta <= alpha) and len(moves) > MAX_VISUAL_BRANCHES:
            hid = stats.add_node("...")
            stats.add_edge(parent_id, hid, is_pruned=True)
            
        return min_eval if min_eval != math.inf else 0
