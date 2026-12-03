import math
import random
import threading
import time

# ---------- board constants ----------
# Each column uses 7 bits (6 rows + 1 guard bit at top). Row 0 is the bottom.

ROWS = 6
COLS = 7
RED = 1
YELLOW = 2

COLUMN_MASKS = [((1 << ROWS) - 1) << (col * 7) for col in range(COLS)]
BOARD_MASK = sum(COLUMN_MASKS)
BOTTOM_MASK = sum(1 << (col * 7) for col in range(COLS))
ODD_ROWS = sum(1 << (col * 7 + row) for col in range(COLS) for row in (0, 2, 4))
EVEN_ROWS = BOARD_MASK ^ ODD_ROWS

CENTER_MASK = COLUMN_MASKS[3]
NEAR_CENTER_MASK = COLUMN_MASKS[2] | COLUMN_MASKS[4]
MIDDLE_MASK = COLUMN_MASKS[1] | COLUMN_MASKS[5]

COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]

WINDOWS = []
for _r in range(ROWS):
    for _c in range(COLS):
        for _dr, _dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            if 0 <= _r + 3 * _dr < ROWS and 0 <= _c + 3 * _dc < COLS:
                WINDOWS.append(sum(1 << ((_c + _dc * i) * 7 + (_r + _dr * i)) for i in range(4)))

# ---------- search settings ----------

WIN_SCORE = 1000
INFINITY = 100000
MAX_TABLE_SIZE = 2000000

EXACT = 0
LOWER = 1
UPPER = 2

LEVELS = {
    "easy":       {"depth": 3,  "seconds": 0.20, "random_chance": 0.30, "slip_chance": 0.25, "slip_margin": 250},
    "medium":     {"depth": 8,  "seconds": 0.55, "random_chance": 0.02, "slip_chance": 0.10, "slip_margin": 50},
    "impossible": {"depth": 20, "seconds": 1.15, "random_chance": 0.00, "slip_chance": 0.00, "slip_margin": 0},
}

ANALYSIS_DEPTH = 16
ANALYSIS_SECONDS = 0.55


# ---------- bit helpers ----------

def count_bits(number):
    return number.bit_count() if hasattr(number, "bit_count") else bin(number).count("1")


def has_four(stones):
    for shift in (1, 7, 6, 8):
        pairs = stones & (stones >> shift)
        if pairs & (pairs >> (2 * shift)):
            return True
    return False


def find_winning_cells(stones, mask):
    result = (stones << 1) & (stones << 2) & (stones << 3)
    for shift in (7, 6, 8):
        pair_before = (stones << shift) & (stones << (2 * shift))
        pair_after = (stones >> shift) & (stones >> (2 * shift))
        result |= pair_before & ((stones << (3 * shift)) | (stones >> shift))
        result |= pair_after & ((stones >> (3 * shift)) | (stones << shift))
    return result & (BOARD_MASK ^ mask)


def play_moves(moves):
    stones = 0
    mask = 0
    for col in moves:
        move = (mask + BOTTOM_MASK) & COLUMN_MASKS[col]
        stones ^= mask
        mask |= move
    return stones, mask


def valid_columns(moves):
    heights = [0] * COLS
    for col in moves:
        heights[col] += 1
    return [col for col in range(COLS) if heights[col] < ROWS]


def win_percent(score):
    if score >= WIN_SCORE - 60:
        return 100.0
    if score <= -(WIN_SCORE - 60):
        return 0.0
    return 100.0 / (1.0 + math.exp(-score / 115.0))


# ---------- engine ----------

class OutOfTime(Exception):
    pass


class Engine:
    def __init__(self):
        self.table = {}
        self.killers = [[0, 0] for _ in range(45)]
        self.nodes = 0
        self.stop_time = 0
        self.lock = threading.Lock()

    def evaluate(self, position, mask, moves, my_wins, opponent_wins):
        opponent = position ^ mask

        if moves % 2 == 0:
            my_good_rows, opp_good_rows = ODD_ROWS, EVEN_ROWS
        else:
            my_good_rows, opp_good_rows = EVEN_ROWS, ODD_ROWS

        score = 48 * count_bits(my_wins & my_good_rows) + 15 * count_bits(my_wins & opp_good_rows)
        score -= 48 * count_bits(opponent_wins & opp_good_rows) + 15 * count_bits(opponent_wins & my_good_rows)

        score += 70 * count_bits(my_wins & (my_wins >> 1))
        score -= 70 * count_bits(opponent_wins & (opponent_wins >> 1))

        for w in WINDOWS:
            if (w & opponent) == 0:
                if count_bits(w & position) == 2:
                    score += 5
            elif (w & position) == 0:
                if count_bits(w & opponent) == 2:
                    score -= 5

        score += 6 * (count_bits(position & CENTER_MASK) - count_bits(opponent & CENTER_MASK))
        score += 3 * (count_bits(position & NEAR_CENTER_MASK) - count_bits(opponent & NEAR_CENTER_MASK))
        score += 1 * (count_bits(position & MIDDLE_MASK) - count_bits(opponent & MIDDLE_MASK))
        return score

    def negamax(self, position, mask, moves, depth, alpha, beta):
        self.nodes += 1
        if self.nodes % 2048 == 0:
            if time.time() > self.stop_time:
                raise OutOfTime()
            # Yield briefly every 8192 nodes so UI thread stays locked at 60 FPS
            if self.nodes % 8192 == 0:
                time.sleep(0.0005)

        possible = (mask + BOTTOM_MASK) & BOARD_MASK

        my_wins = find_winning_cells(position, mask)
        if my_wins & possible:
            return WIN_SCORE - (moves + 1)

        opponent = position ^ mask
        opponent_wins = find_winning_cells(opponent, mask)
        safe_moves = possible
        forced = possible & opponent_wins
        if forced:
            if forced & (forced - 1):
                return -(WIN_SCORE - (moves + 2))
            safe_moves = forced

        safe_moves &= ~(opponent_wins >> 1)
        if safe_moves == 0:
            return -(WIN_SCORE - (moves + 2))

        if moves >= ROWS * COLS - 2:
            return 0

        if depth == 0:
            return self.evaluate(position, mask, moves, my_wins, opponent_wins)

        key = (position << 49) | mask
        best_known_move = 0
        saved = self.table.get(key)
        if saved is not None:
            saved_depth, saved_score, saved_kind, best_known_move = saved
            if saved_depth >= depth:
                if saved_kind == EXACT:
                    return saved_score
                if saved_kind == LOWER:
                    alpha = max(alpha, saved_score)
                else:
                    beta = min(beta, saved_score)
                if alpha >= beta:
                    return saved_score

        k1, k2 = self.killers[moves]
        ordered = []
        for col in COLUMN_ORDER:
            move = safe_moves & COLUMN_MASKS[col]
            if move == 0:
                continue
            priority = 0
            if move == best_known_move:
                priority += 2500
            elif move == k1:
                priority += 950
            elif move == k2:
                priority += 750
            if depth > 2:
                priority += 14 * count_bits(find_winning_cells(position | move, mask | move))
            ordered.append((priority, move))
        ordered.sort(key=lambda item: item[0], reverse=True)

        start_alpha = alpha
        best_score = -INFINITY
        best_move = 0

        for _, move in ordered:
            score = -self.negamax(opponent, mask | move, moves + 1, depth - 1, -beta, -alpha)
            if score > best_score:
                best_score = score
                best_move = move
            if score > alpha:
                alpha = score
            if alpha >= beta:
                if move != k1:
                    self.killers[moves] = [move, k1]
                break

        if best_score <= start_alpha:
            kind = UPPER
        elif best_score >= beta:
            kind = LOWER
        else:
            kind = EXACT

        self.table[key] = (depth, best_score, kind, best_move)
        return best_score

    def search_root(self, position, mask, count, depth, all_moves, first_col):
        possible = (mask + BOTTOM_MASK) & BOARD_MASK
        columns = [first_col] + [col for col in COLUMN_ORDER if col != first_col]
        scores = {}
        best = -INFINITY

        for col in columns:
            move = possible & COLUMN_MASKS[col]
            if move == 0:
                continue
            if has_four(position | move):
                score = WIN_SCORE - (count + 1)
            else:
                floor = -INFINITY if all_moves else best
                score = -self.negamax(position ^ mask, mask | move, count + 1, depth - 1, -INFINITY, -floor)
            scores[col] = score
            best = max(best, score)
        return scores

    def search(self, moves, max_depth, seconds, all_moves):
        position, mask = play_moves(moves)
        count = len(moves)
        self.nodes = 0
        self.stop_time = time.time() + seconds
        if len(self.table) > MAX_TABLE_SIZE:
            self.table.clear()

        scores = {}
        reached = 0
        first_col = 3

        for depth in range(1, max_depth + 1):
            try:
                depth_scores = self.search_root(position, mask, count, depth, all_moves, first_col)
            except OutOfTime:
                break
            scores = depth_scores
            reached = depth
            first_col = max(scores, key=scores.get)

            if all_moves:
                decided = all(abs(score) >= WIN_SCORE - 60 for score in scores.values())
            else:
                decided = abs(scores[first_col]) >= WIN_SCORE - 60
            if decided or time.time() > self.stop_time:
                break
        return scores, reached

    # ----- bot move selection -----

    def choose_move(self, moves, level):
        with self.lock:
            settings = LEVELS[level]
            started = time.time()
            valid = valid_columns(moves)

            if level in ("medium", "impossible"):
                if len(moves) == 0:
                    return 3, {"depth": 42, "nodes": 1, "seconds": 0.0, "score": 30}
                if level == "impossible" and len(moves) == 1 and moves[0] in (0, 1, 5, 6):
                    return 3, {"depth": 42, "nodes": 1, "seconds": 0.0, "score": 65}

            if random.random() < settings["random_chance"]:
                return random.choice(valid), {"depth": 0, "nodes": 0, "seconds": 0.0, "score": 0}

            uses_slips = settings["slip_chance"] > 0
            scores, depth = self.search(moves, settings["depth"], settings["seconds"], uses_slips)
            if not scores:
                return random.choice(valid), {"depth": 0, "nodes": 0, "seconds": 0.0, "score": 0}

            ranked = sorted(scores, key=lambda col: scores[col], reverse=True)
            choice = ranked[0]

            if uses_slips and random.random() < settings["slip_chance"]:
                close = [col for col in ranked[1:] if scores[col] >= scores[choice] - settings["slip_margin"]]
                if close:
                    choice = random.choice(close)

            info = {
                "depth": depth,
                "nodes": self.nodes,
                "seconds": time.time() - started,
                "score": scores.get(choice, 0),
            }
            return choice, info

    # ----- game review -----

    def analyze_game(self, moves, starting_player=RED, on_progress=None):
        with self.lock:
            total = len(moves)
            heights = [0] * COLS
            entries = []
            red_percent = []
            prev_opponent_blundered = False

            for index, played in enumerate(moves):
                if on_progress is not None and on_progress(index, total) is False:
                    return None

                before = moves[:index]
                scores, depth = self.search(before, ANALYSIS_DEPTH, ANALYSIS_SECONDS, True)

                best_col = max(scores, key=scores.get)
                best_score = scores[best_col]
                played_score = scores[played]
                best_win = win_percent(best_score)
                mover = starting_player if index % 2 == 0 else (YELLOW if starting_player == RED else RED)
                red_percent.append(best_win if mover == RED else 100.0 - best_win)

                position, mask = play_moves(before)
                possible = (mask + BOTTOM_MASK) & BOARD_MASK
                my_wins = find_winning_cells(position, mask)
                opp_wins = find_winning_cells(position ^ mask, mask)

                is_immediate_win = bool(my_wins & possible & COLUMN_MASKS[best_col])
                is_forced_block = bool(opp_wins & possible & COLUMN_MASKS[best_col])
                obvious = is_immediate_win or is_forced_block

                label, loss = classify_move(scores, played, best_col, obvious, prev_opponent_blundered)
                prev_opponent_blundered = label in ("Mistake", "Blunder")

                best_note = chr(97 + best_col) + str(heights[best_col] + 1)
                played_note = chr(97 + played) + str(heights[played] + 1)
                comment = build_move_comment(
                    label=label,
                    played_col=played,
                    best_col=best_col,
                    best_note=best_note,
                    played_score=played_score,
                    best_score=best_score,
                    is_immediate_win=is_immediate_win,
                    is_forced_block=is_forced_block,
                )

                entries.append({
                    "player": mover,
                    "column": played,
                    "notation": played_note,
                    "label": label,
                    "comment": comment,
                    "loss": loss,
                    "best_column": best_col,
                    "best_notation": best_note,
                    "depth": depth,
                })
                heights[played] += 1

            red_percent.append(final_red_percent(moves, starting_player))

            return {
                "moves": entries,
                "red_percent": red_percent,
                "accuracy": {
                    RED: accuracy_of(entries, RED),
                    YELLOW: accuracy_of(entries, YELLOW),
                },
            }


def build_move_comment(label, played_col, best_col, best_note, played_score, best_score, is_immediate_win, is_forced_block):
    if label == "Brilliant":
        return "Finds a deep tactical setup that forces a winning edge."
    if label == "Great":
        return "Only strong move here—keeps full control of the board."
    if label == "Best":
        if is_immediate_win:
            return "Completes four in a row to seal the game."
        if is_forced_block:
            return "Blocks the opponent's immediate four-in-a-row threat."
        if best_score >= WIN_SCORE - 60:
            return "Locks in a forced win sequence."
        if played_col == 3:
            return "Claims key central control and opens multiple lines."
        return "Top engine choice—keeps maximum pressure."
    if label == "Excellent":
        return f"Very solid play, nearly as strong as {best_note}."
    if label == "Good":
        return f"Playable move, though {best_note} builds stronger threats."
    if label == "Miss":
        if is_immediate_win:
            return f"Missed a winning four-in-a-row on {best_note}!"
        return f"Missed a big chance to punish on {best_note}."
    if label == "Inaccuracy":
        return f"Slight slip—{best_note} kept better central pressure."
    if label == "Mistake":
        if is_forced_block:
            return f"Failed to block the threat on {best_note}."
        return f"Loses momentum; {best_note} was much safer."
    if is_forced_block:
        return f"Leaves {best_note} open for an immediate opponent win."
    if played_score <= -(WIN_SCORE - 60):
        return f"Hands the opponent a forced win; {best_note} survived."
    return f"Major error—allows the opponent to take over via {best_note}."


def classify_move(scores, played, best_col, obvious, opponent_just_blundered):
    wins = sorted((win_percent(score) for score in scores.values()), reverse=True)
    best_win = wins[0]
    second_win = wins[1] if len(wins) > 1 else best_win
    gap = best_win - second_win
    played_win = win_percent(scores[played])
    loss = max(0.0, best_win - played_win)

    if loss <= 1.5:
        if gap >= 32 and not obvious and best_win >= 35:
            return "Brilliant", loss
        if gap >= 14 and not obvious:
            return "Great", loss
        return "Best", loss

    if loss <= 5.0:
        return "Excellent", loss
    if loss <= 12.0:
        return "Good", loss

    if opponent_just_blundered and best_win >= 65.0 and loss >= 15.0:
        return "Miss", loss

    if loss <= 22.0:
        return "Inaccuracy", loss
    if loss <= 40.0:
        return "Mistake", loss
    return "Blunder", loss


def final_red_percent(moves, starting_player):
    if not moves:
        return 50.0
    position, mask = play_moves(moves)
    last_mover_stones = position ^ mask
    if has_four(last_mover_stones):
        second_player = YELLOW if starting_player == RED else RED
        last_mover = starting_player if len(moves) % 2 == 1 else second_player
        return 100.0 if last_mover == RED else 0.0
    return 50.0


def accuracy_of(entries, player):
    player_moves = [entry["loss"] for entry in entries if entry["player"] == player]
    if not player_moves:
        return 100.0
    move_scores = [103.1668 * math.exp(-0.04354 * loss) - 3.1669 for loss in player_moves]
    avg = sum(max(0.0, min(100.0, s)) for s in move_scores) / len(move_scores)
    return round(avg, 1)