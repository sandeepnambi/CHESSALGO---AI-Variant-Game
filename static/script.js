// script.js
class ChessalgoGame {
    constructor() {
        this.board = Array(8).fill(null).map(() => Array(8).fill(null));
        this.score = 1000;
        this.turn = 'user';
        this.level = 'Easy';
        this.username = '';
        this.winner = null;
        this.selected = null;
        this.validMoves = [];
        
        // AI Graph Storage
        this.aiGraphs = [];
        this.currentGraphIndex = 0;
        this.graphZoomLevel = 1.0;
        this.network = null; // Vis.js network instance

        this.initDOM();
        this.attachListeners();
    }

    initDOM() {
        // Screens
        this.screen1 = document.getElementById('screen-1');
        this.screen2 = document.getElementById('screen-2');
        this.screen3 = document.getElementById('screen-3');
        this.screen4 = document.getElementById('screen-4');

        // Main game spans
        this.usernameInput = document.getElementById('username');
        this.scoreSpan = document.getElementById('display-score');
        this.turnSpan = document.getElementById('turn-display');
        this.userSpan = document.getElementById('display-username');
        this.levelSpan = document.getElementById('display-level');
        this.boardWrapper = document.querySelector('.board-wrapper');
        this.moveLog = document.getElementById('move-log');
        
        // Modal Overlays
        this.gameOverOverlay = document.getElementById('game-over-overlay');
        
        // Graph Viewer Elements
        this.graphCanvas = document.getElementById('ai-graph-fullscreen');
        this.graphLevelTag = document.getElementById('graph-level-tag');
        this.graphTurnIndicator = document.getElementById('graph-turn-indicator');
        this.graphMoveContext = document.getElementById('graph-move-context');
        this.graphStatsSummary = document.getElementById('graph-stats-summary');
        
        this.prevGraphBtn = document.getElementById('prev-graph-btn');
        this.nextGraphBtn = document.getElementById('next-graph-btn');
        this.viewGraphsBtn = document.getElementById('view-graphs-btn');
        
        this.zoomInBtn = document.getElementById('btn-zoom-in');
        this.zoomOutBtn = document.getElementById('btn-zoom-out');
        this.zoomFitBtn = document.getElementById('btn-zoom-fit');
    }

    attachListeners() {
        document.getElementById('next-to-rules').onclick = () => {
            this.username = this.usernameInput.value.trim() || 'Player 1';
            this.switchScreen(this.screen1, this.screen2);
        };

        document.getElementById('back-to-name').onclick = () => {
            this.switchScreen(this.screen2, this.screen1);
        };

        document.getElementById('start-btn').onclick = () => {
            this.level = document.querySelector('input[name="level"]:checked').value;
            this.userSpan.innerText = this.username;
            this.levelSpan.innerText = this.level;
            
            this.switchScreen(this.screen2, this.screen3);
            this.initializeBoard();
            this.buildBoardHTML();
            this.renderState();
        };

        // Graph Viewer Buttons
        this.viewGraphsBtn.onclick = () => {
            if (this.aiGraphs.length === 0) {
                alert("No AI moves were recorded (Easy mode or immediate loss).");
                return;
            }
            this.gameOverOverlay.classList.add('hidden');
            this.switchScreen(this.screen3, this.screen4);
            
            this.graphLevelTag.innerText = this.level;
            this.currentGraphIndex = 0;
            
            // Critical Fix: Wait for the DOM's flexbox to finish rendering 
            // the new active screen before initializing Vis.js canvas logic
            setTimeout(() => {
                this.renderCurrentGraph();
            }, 100);
        };

        this.prevGraphBtn.onclick = () => {
            if (this.currentGraphIndex > 0) {
                this.currentGraphIndex--;
                this.renderCurrentGraph();
            }
        };

        this.nextGraphBtn.onclick = () => {
            if (this.currentGraphIndex < this.aiGraphs.length - 1) {
                this.currentGraphIndex++;
                this.renderCurrentGraph();
            }
        };

        this.zoomInBtn.onclick = () => {
            if (this.network) {
                const newScale = this.network.getScale() * 1.3;
                this.network.moveTo({ scale: newScale, animation: { duration: 200 } });
            }
        };

        this.zoomOutBtn.onclick = () => {
            if (this.network) {
                const newScale = this.network.getScale() / 1.3;
                this.network.moveTo({ scale: newScale, animation: { duration: 200 } });
            }
        };

        this.zoomFitBtn.onclick = () => {
            if (this.network) {
                this.network.moveTo({ scale: 1.0, animation: { duration: 300 } });
                const viewport = document.getElementById('ai-graph-viewport');
                if (viewport) {
                    viewport.scrollLeft = 2000 - (viewport.clientWidth / 2);
                    viewport.scrollTop = 0;
                }
            }
        };

        document.getElementById('close-graph-btn').onclick = () => location.reload();

        document.getElementById('restart-btn').onclick = () => location.reload();
        document.getElementById('over-restart-btn').onclick = () => location.reload();
    }

    switchScreen(fromScreen, toScreen) {
        fromScreen.classList.remove('active');
        toScreen.classList.add('active');
    }

    getPieceUnicode(piece) {
        if (!piece) return '';
        if (piece.type === 'K') return '♔';
        if (piece.type === 'B') return '♖';
        if (piece.type === 'k') return '♚';
        return '';
    }

    getAlgebraic(r, c) {
        const letters = ['a','b','c','d','e','f','g','h'];
        return letters[c] + (8 - r);
    }

    initializeBoard() {
        this.board[7][4] = { owner: 'user', type: 'K' }; 
        this.board[7][0] = { owner: 'user', type: 'B' }; 
        this.board[0][4] = { owner: 'ai', type: 'k' };   
    }

    buildBoardHTML() {
        this.boardWrapper.innerHTML = '';

        const coordsCol = document.createElement('div');
        coordsCol.className = 'coords-col';
        for (let i = 8; i >= 1; i--) {
            const span = document.createElement('span');
            span.innerText = i;
            coordsCol.appendChild(span);
        }
        this.boardWrapper.appendChild(coordsCol);

        const inner = document.createElement('div');
        inner.className = 'board-inner';

        this.boardDiv = document.createElement('div');
        this.boardDiv.className = 'chess-table';
        inner.appendChild(this.boardDiv);

        const coordsRow = document.createElement('div');
        coordsRow.className = 'coords-row';
        ['a','b','c','d','e','f','g','h'].forEach(l => {
            const span = document.createElement('div');
            span.innerText = l;
            coordsRow.appendChild(span);
        });
        inner.appendChild(coordsRow);

        this.boardWrapper.appendChild(inner);
    }

    renderState() {
        this.boardDiv.innerHTML = '';
        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                const tile = document.createElement('div');
                tile.className = `tile ${(r + c) % 2 === 0 ? 'light' : 'dark'}`;

                const piece = this.board[r][c];
                if (piece) {
                    tile.innerText = this.getPieceUnicode(piece);
                    tile.classList.add('piece', piece.owner);
                }

                if (this.selected && this.selected.r === r && this.selected.c === c) {
                    tile.classList.add('highlight');
                }

                if (this.validMoves.some(m => m[0] === r && m[1] === c)) {
                    tile.classList.add('valid-move');
                }

                tile.onclick = () => this.handleTileClick(r, c);
                this.boardDiv.appendChild(tile);
            }
        }
        this.scoreSpan.innerText = this.score;
        this.turnSpan.innerText = this.turn === 'user' ? `${this.username.toUpperCase()}'S TURN` : "AI'S TURN";
        this.turnSpan.style.background = this.turn === 'user' ? '#779556' : '#eb6161';
    }

    handleTileClick(r, c) {
        if (this.winner || this.turn !== 'user') return;

        const piece = this.board[r][c];

        if (this.selected) {
            const move = this.validMoves.find(m => m[0] === r && m[1] === c);
            if (move) {
                this.executeMove(this.selected.r, this.selected.c, r, c);
                return;
            }
        }

        if (piece && piece.owner === 'user') {
            this.selected = { r, c };
            this.validMoves = this.getValidMoves(r, c);
        } else {
            this.selected = null;
            this.validMoves = [];
        }
        this.renderState();
    }

    getValidMoves(r, c) {
        const piece = this.board[r][c];
        if (!piece) return [];
        let moves = [];

        if (piece.type === 'K') {
            const directions = [[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]];
            directions.forEach(([dr, dc]) => {
                const nr = r + dr, nc = c + dc;
                if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8) {
                    const target = this.board[nr][nc];
                    if (!target || target.owner !== 'user') moves.push([nr, nc]);
                }
            });
        } else if (piece.type === 'B') {
            const directions = [[-1,0],[1,0],[0,-1],[0,1]];
            directions.forEach(([dr, dc]) => {
                let nr = r + dr, nc = c + dc;
                while (nr >= 0 && nr < 8 && nc >= 0 && nc < 8) {
                    const target = this.board[nr][nc];
                    if (!target) {
                        moves.push([nr, nc]);
                    } else if (target.owner !== 'user') {
                        moves.push([nr, nc]);
                        break;
                    } else break;
                    nr += dr; nc += dc;
                }
            });
        }
        return moves;
    }

    executeMove(sr, sc, er, ec, isAI = false) {
        const piece = this.board[sr][sc];
        const target = this.board[er][ec];

        let pointsDeducted = 0;
        if (!isAI) {
            pointsDeducted = (piece.type === 'K' ? 10 : 20);
            this.score -= pointsDeducted;
        }

        if (target) {
            if (target.type === 'k') { this.score += 100; this.winner = 'user'; }
            if (target.type === 'K') { this.score -= 100; this.winner = 'ai'; }
        }

        this.board[er][ec] = piece;
        this.board[sr][sc] = null;
        
        const pieceSymbol = this.getPieceUnicode(piece);
        const fromAlg = this.getAlgebraic(sr, sc);
        const toAlg = this.getAlgebraic(er, ec);
        
        let ptsHtml = "";
        if (pointsDeducted > 0) {
            ptsHtml = ` <span style="color: #ff6b6b; font-size: 12px; margin-left: 10px;">[-${pointsDeducted} pts]</span>`;
        }

        this.logMove(isAI ? 'AI' : this.username, pieceSymbol, fromAlg, toAlg, ptsHtml);
        
        this.selected = null;
        this.validMoves = [];
        this.turn = isAI ? 'user' : 'ai';
        this.renderState();

        if (this.winner) {
            this.showGameOver();
        } else if (this.turn === 'ai') {
            setTimeout(() => this.triggerAIMove(), 500);
        }
    }

    logMove(player, symbol, fromAlg, toAlg, ptsHtml = "") {
        const div = document.createElement('div');
        div.innerHTML = `<strong>${player}:</strong> ${symbol} ${fromAlg} &rarr; ${toAlg}${ptsHtml}`;
        this.moveLog.prepend(div);
    }

    async triggerAIMove() {
        this.turnSpan.innerText = "AI COMPUTING...";
        
        try {
            const response = await fetch('/get_ai_move', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    state: { board: this.board, score: this.score, turn: this.turn, level: this.level, winner: this.winner },
                    level: this.level
                })
            });
            const data = await response.json();

            if (data.success) {
                // Store AI tree memory for post-game visualization
                if (data.tree && data.tree.nodes.length > 0) {
                    const fromAlg = this.getAlgebraic(data.start[0], data.start[1]);
                    const toAlg = this.getAlgebraic(data.end[0], data.end[1]);
                    const contextStr = `AI Moved ♚ from ${fromAlg} to ${toAlg}`;
                    
                    this.aiGraphs.push({
                        nodes: data.tree.nodes,
                        edges: data.tree.edges,
                        context: contextStr,
                        stats: data.stats
                    });
                }
                
                this.executeMove(data.start[0], data.start[1], data.end[0], data.end[1], true);
            }
        } catch (err) {
            console.error("AI Move failed", err);
        }
    }

    // --- Graph Rendering Logic ---
    renderCurrentGraph() {
        if (this.network) {
            this.network.destroy();
            this.network = null;
        }

        const graphData = this.aiGraphs[this.currentGraphIndex];
        
        // Update UI controls
        this.graphTurnIndicator.innerText = `Turn ${this.currentGraphIndex + 1} / ${this.aiGraphs.length}`;
        this.prevGraphBtn.disabled = this.currentGraphIndex === 0;
        this.nextGraphBtn.disabled = this.currentGraphIndex === this.aiGraphs.length - 1;
        
        this.graphMoveContext.innerHTML = `<strong>${graphData.context}</strong>`;
        let statsStr = `Nodes Explored: ${graphData.stats.nodes_explored}`;
        if (this.level === 'Hard') statsStr += ` | Pruned Branches: <span style="color:#ff6b6b">${graphData.stats.pruned_branches}</span>`;
        this.graphStatsSummary.innerHTML = statsStr;

        // Polish the nodes for the big screen
        let formattedNodes = JSON.parse(JSON.stringify(graphData.nodes)); // Clone
        formattedNodes.forEach(n => {
            if (n.group === 'root') n.color = { background: '#ffd166', border: '#d9a028' };
            else if (n.group === 'chosen') n.color = { background: '#06d6a0', border: '#04a178' };
            else n.color = { background: '#ffffff', border: '#aaaaaa' };
            n.font = { size: 14, face: 'Inter', multi: true };
        });

        const data = {
            nodes: new vis.DataSet(formattedNodes),
            edges: new vis.DataSet(graphData.edges)
        };
        
        const options = {
            width: '100%',
            height: '100%',
            layout: {
                hierarchical: {
                    direction: "UD",
                    sortMethod: "directed",
                    levelSeparation: 150,
                    nodeSpacing: 250,
                    parentCentralization: true
                }
            },
            physics: false,
            interaction: {
                zoomView: false,
                dragView: false,
                dragNodes: false,
                navigationButtons: false,
                keyboard: false,
                tooltipDelay: 200
            },
            edges: {
                font: { size: 14, align: 'middle', background: '#ebecd0' },
                color: { color: '#555', highlight: '#000' },
                width: 2,
                smooth: { type: 'cubicBezier', forceDirection: 'vertical', roundness: 0.5 }
            },
            nodes: {
                shape: 'box',
                margin: 16,
                borderWidth: 2,
                shadow: true
            }
        };

        // The scale resets automatically when network is recreated

        this.network = new vis.Network(this.graphCanvas, data, options);
        
        // Ensure network properly fits viewport after rendering
        setTimeout(() => {
            if (this.network) {
                const viewport = document.getElementById('ai-graph-viewport');
                if (viewport) {
                    viewport.scrollLeft = 2000 - (viewport.clientWidth / 2);
                    viewport.scrollTop = 0;
                }
            }
        }, 300);
    }

    showGameOver() {
        this.gameOverOverlay.classList.remove('hidden');
        document.getElementById('winner-tag').innerText = this.winner === 'user' ? '🎉 You Win!' : '💻 AI Wins!';
        document.getElementById('final-stats').innerText = `Final Balance: ${this.score} Points`;
        
        if (this.aiGraphs.length > 0) {
            this.viewGraphsBtn.style.display = 'inline-block';
        } else {
            this.viewGraphsBtn.style.display = 'none';
        }
    }
}

window.onload = () => {
    new ChessalgoGame();
};
