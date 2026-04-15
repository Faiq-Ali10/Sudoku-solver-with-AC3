import copy


class SudokuCSP:
    def __init__(self, board):
        # Initialize variables for the 9x9 grid
        self.variables = []
        for r in range(9):
            for c in range(9):
                self.variables.append((r, c))

        # Initialize domains for each variable
        self.domains = {}
        for r in range(9):
            for c in range(9):
                if board[r][c] != 0:
                    self.domains[(r, c)] = [board[r][c]]
                else:
                    self.domains[(r, c)] = [1, 2, 3, 4, 5, 6, 7, 8, 9]

        # Initialize neighbors for constraints
        self.neighbors = {}
        for r in range(9):
            for c in range(9):
                self.neighbors[(r, c)] = self.get_neighbors(r, c)

        # Track metrics
        self.calls = 0
        self.failures = 0

    def get_neighbors(self, r, c):
        neighbors = set()
        # Add row and column neighbors
        for i in range(9):
            if i != c:
                neighbors.add((r, i))
            if i != r:
                neighbors.add((i, c))

        # Add 3x3 box neighbors
        box_r = (r // 3) * 3
        box_c = (c // 3) * 3
        for i in range(3):
            for j in range(3):
                if (box_r + i, box_c + j) != (r, c):
                    neighbors.add((box_r + i, box_c + j))
        return list(neighbors)


def ac3(csp):
    # Enforce arc consistency using AC3
    queue = []
    for xi in csp.variables:
        for xj in csp.neighbors[xi]:
            queue.append((xi, xj))

    while queue:
        xi, xj = queue.pop(0)
        if revise(csp, xi, xj):
            if not csp.domains[xi]:
                return False
            for xk in csp.neighbors[xi]:
                if xk != xj:
                    queue.append((xk, xi))
    return True


def revise(csp, xi, xj):
    revised = False
    for x in csp.domains[xi][:]:
        # If xj has only one value and it equals x, x is invalid for xi
        if len(csp.domains[xj]) == 1 and csp.domains[xj][0] == x:
            csp.domains[xi].remove(x)
            revised = True
    return revised


def is_complete(assignment):
    return len(assignment) == 81


def select_unassigned_variable(csp, assignment):
    # Minimum Remaining Values heuristic
    unassigned = [v for v in csp.variables if v not in assignment]
    return min(unassigned, key=lambda v: len(csp.domains[v]))


def order_domain_values(csp, var, assignment):
    return csp.domains[var]


def is_consistent(var, value, assignment, csp):
    for neighbor in csp.neighbors[var]:
        if neighbor in assignment and assignment[neighbor] == value:
            return False
    return True


def forward_check(csp, var, value, assignment):
    pruned = {}
    for neighbor in csp.neighbors[var]:
        if neighbor not in assignment:
            if value in csp.domains[neighbor]:
                csp.domains[neighbor].remove(value)
                if neighbor not in pruned:
                    pruned[neighbor] = []
                pruned[neighbor].append(value)
                if not csp.domains[neighbor]:
                    return False, pruned
    return True, pruned


def backtrack(assignment, csp):
    csp.calls += 1
    if is_complete(assignment):
        return assignment

    var = select_unassigned_variable(csp, assignment)
    for value in order_domain_values(csp, var, assignment):
        if is_consistent(var, value, assignment, csp):
            assignment[var] = value

            # Apply forward checking
            success, pruned = forward_check(csp, var, value, assignment)

            if success:
                result = backtrack(assignment, csp)
                if result:
                    return result

            # Restore pruned domains upon failure
            for n, vals in pruned.items():
                csp.domains[n].extend(vals)

            del assignment[var]

    csp.failures += 1
    return None


def solve_sudoku(board):
    csp = SudokuCSP(board)

    # Preprocess with AC3
    ac3(csp)

    # Initialize assignment with known values after AC3
    assignment = {}
    for var in csp.variables:
        if len(csp.domains[var]) == 1:
            assignment[var] = csp.domains[var][0]

    result = backtrack(assignment, csp)
    return result, csp.calls, csp.failures


def read_board(filename):
    board = []
    with open(filename, "r") as f:
        for line in f:
            clean_line = line.strip()
            if clean_line:
                row = [int(char) for char in clean_line]
                board.append(row)
    return board


def print_board(assignment):
    if not assignment:
        print("No solution found.")
        return
    for r in range(9):
        row_str = ""
        for c in range(9):
            row_str += str(assignment[(r, c)]) + " "
        print(row_str)


if __name__ == "__main__":
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]
    for file in files:
        try:
            print("=" * 30)
            print("Solving " + file)
            board = read_board(file)
            solution, calls, failures = solve_sudoku(board)
            print("Solution:")
            print_board(solution)
            print("BACKTRACK calls: " + str(calls))
            print("BACKTRACK failures: " + str(failures))
        except FileNotFoundError:
            print("File " + file + " not found.")
