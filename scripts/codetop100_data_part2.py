"""CodeTop 100 extra problems (Part 2: 16 problems)."""

SPECS_PART2 = [
    {
        "id": 695,
        "slug": "max-area-of-island",
        "title": "岛屿的最大面积",
        "difficulty": "MEDIUM",
        "category": "图论",
        "vsCategory": "图论 (Graph)",
        "topic": "图/DFS/BFS",
        "desc": "给你一个大小为 m x n 的二进制矩阵 grid。岛屿是由一些相邻（水平或竖直）的 1（代表陆地）构成的组合。计算并返回 grid 中最大的岛屿面积，如果没有岛屿则返回 0。",
        "acmInput": "第一行两个整数 m 和 n。\n接下来 m 行每行 n 个空格分隔的 0/1 整数。",
        "acmOutput": "输出一个整数，表示最大岛屿面积。",
        "judge": "tokens",
        "explain": "遍历网格，遇到未访问的陆地 1 就启动 DFS/BFS 泛洪并原地置 0 计数，维护全局最大面积。\n时间 O(m * n)，空间 O(m * n)。",
        "constraints": "1 <= m, n <= 50；grid[i][j] 为 0 或 1",
        "idea": [
            "扫描每个单元格，若为 1 则启动 DFS 或迭代栈搜索。",
            "每次访问陆地立即改为 0 防止重复统计，并累加当前岛屿面积。",
            "取所有岛屿面积的最大值返回。",
        ],
        "complexity": "时间 O(m * n)，空间 O(m * n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "maxAreaOfIsland",
            "params": [{"name": "grid", "type": "int[][]", "desc": "0/1 二维网格"}],
            "returns": "int",
            "returnsDesc": "最大岛屿面积",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "4 5\n0 0 1 0 0\n0 1 1 1 0\n0 0 1 0 0\n0 0 0 0 1\n", "output": "5\n"},
            {"input": "1 8\n0 0 0 0 0 0 0 0\n", "output": "0\n"},
            {"input": "1 1\n1\n", "output": "1\n"},
            {"input": "2 2\n1 1\n1 1\n", "output": "4\n"},
            {"input": "3 3\n1 0 1\n0 1 0\n1 0 1\n", "output": "1\n"},
        ],
        "coreTests": [
            {"args": [[[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 1]]], "expected": 5},
            {"args": [[[0, 0, 0, 0, 0, 0, 0, 0]]], "expected": 0},
            {"args": [[[1]]], "expected": 1},
            {"args": [[[1, 1], [1, 1]]], "expected": 4},
            {"args": [[[1, 0, 1], [0, 1, 0], [1, 0, 1]]], "expected": 1},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def maxAreaOfIsland(self, grid):
        m, n = len(grid), len(grid[0])
        best = 0
        for i in range(m):
            for j in range(n):
                if grid[i][j] != 1:
                    continue
                area = 0
                st = [(i, j)]
                grid[i][j] = 0
                while st:
                    r, c = st.pop()
                    area += 1
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                            grid[nr][nc] = 0
                            st.append((nr, nc))
                if area > best:
                    best = area
        return best
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    m, n = int(data[0]), int(data[1])
    grid = []
    idx = 2
    for _ in range(m):
        grid.append([int(x) for x in data[idx:idx + n]])
        idx += n
    best = 0
    for i in range(m):
        for j in range(n):
            if grid[i][j] != 1:
                continue
            area = 0
            st = [(i, j)]
            grid[i][j] = 0
            while st:
                r, c = st.pop()
                area += 1
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = 0
                        st.append((nr, nc))
            if area > best:
                best = area
    print(best)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int maxAreaOfIsland(vector<vector<int>>& grid) {
        int m = (int)grid.size(), n = (int)grid[0].size(), best = 0;
        const int dirs[4][2] = {{1,0},{-1,0},{0,1},{0,-1}};
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (grid[i][j] != 1) continue;
                int area = 0;
                vector<pair<int,int>> st = {{i, j}};
                grid[i][j] = 0;
                while (!st.empty()) {
                    auto [r, c] = st.back(); st.pop_back();
                    area++;
                    for (auto& d : dirs) {
                        int nr = r + d[0], nc = c + d[1];
                        if (nr >= 0 && nr < m && nc >= 0 && nc < n && grid[nr][nc] == 1) {
                            grid[nr][nc] = 0;
                            st.push_back({nr, nc});
                        }
                    }
                }
                best = max(best, area);
            }
        }
        return best;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m, n;
    if (!(cin >> m >> n)) return 0;
    vector<vector<int>> g(m, vector<int>(n));
    for (int i = 0; i < m; i++)
        for (int j = 0; j < n; j++) cin >> g[i][j];
    const int dirs[4][2] = {{1,0},{-1,0},{0,1},{0,-1}};
    int best = 0;
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (g[i][j] != 1) continue;
            int area = 0;
            vector<pair<int,int>> st = {{i, j}};
            g[i][j] = 0;
            while (!st.empty()) {
                auto [r, c] = st.back(); st.pop_back();
                area++;
                for (auto& d : dirs) {
                    int nr = r + d[0], nc = c + d[1];
                    if (nr >= 0 && nr < m && nc >= 0 && nc < n && g[nr][nc] == 1) {
                        g[nr][nc] = 0;
                        st.push_back({nr, nc});
                    }
                }
            }
            best = max(best, area);
        }
    }
    cout << best << '\\n';
    return 0;
}
""",
            },
            "c": """int maxAreaOfIsland(int** grid, int gridSize, int* gridColSize) {
    int m = gridSize, n = gridColSize[0], best = 0;
    int dirs[4][2] = {{1,0},{-1,0},{0,1},{0,-1}};
    int sr[2600], sc[2600];
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (grid[i][j] != 1) continue;
            int top = 0, area = 0;
            sr[top] = i; sc[top++] = j;
            grid[i][j] = 0;
            while (top > 0) {
                int r = sr[--top], c = sc[top];
                area++;
                for (int d = 0; d < 4; d++) {
                    int nr = r + dirs[d][0], nc = c + dirs[d][1];
                    if (nr >= 0 && nr < m && nc >= 0 && nc < n && grid[nr][nc] == 1) {
                        grid[nr][nc] = 0;
                        sr[top] = nr; sc[top++] = nc;
                    }
                }
            }
            if (area > best) best = area;
        }
    }
    return best;
}
""",
        },
    },
    {
        "id": 470,
        "slug": "implement-rand10-using-rand7",
        "title": "用 Rand7() 实现 Rand10()",
        "difficulty": "MEDIUM",
        "category": "技巧",
        "vsCategory": "技巧 (Bit Manipulation / Math)",
        "topic": "数学/拒绝采样",
        "desc": "给定方法 rand7 可生成 [1, 7] 范围内的均匀随机整数，请编写方法 rand10 生成 [1, 10] 范围内的均匀随机整数。评测将调用 n 次并检验范围与分布均匀性。",
        "acmInput": "一行一个整数 n，表示调用 rand10() 的次数。",
        "acmOutput": "输出一行 n 个空格分隔的 [1, 10] 区间整数。",
        "judge": "rand10",
        "explain": "拒绝采样：(rand7() - 1) * 7 + rand7() 可等概率生成 [1, 49]；仅保留 <= 40 的结果，再按 (x - 1) % 10 + 1 映射到 [1, 10]。\n期望调用 rand7 约 2.45 次。",
        "constraints": "1 <= n <= 10^5",
        "idea": [
            "调用两次 rand7() 拼成 [1, 49] 上的等概率随机整数 idx。",
            "若 idx > 40 则丢弃重来（拒绝采样），保证剩余 40 个数均匀对应 1..10。",
            "返回 (idx - 1) % 10 + 1。",
        ],
        "complexity": "期望时间 O(1)，空间 O(1)。",
        "core": {
            "kind": "rand10",
            "className": "Solution",
            "method": "rand10",
            "params": [{"name": "n", "type": "int", "desc": "调用次数"}],
            "returns": "int[]",
            "returnsDesc": "n 次 rand10() 返回值数组",
            "mutates": -1,
            "comparison": "rand10",
        },
        "acmTests": [
            {"input": "1\n", "output": "5\n"},
            {"input": "5\n", "output": "1 2 3 4 5\n"},
            {"input": "20\n", "output": "1 2 3 4 5 6 7 8 9 10 1 2 3 4 5 6 7 8 9 10\n"},
            {"input": "2000\n", "output": "UNIFORM\n"},
            {"input": "3000\n", "output": "UNIFORM\n"},
        ],
        "coreTests": [
            {"args": [1], "expected": [1]},
            {"args": [5], "expected": [1, 2, 3, 4, 5]},
            {"args": [20], "expected": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]},
            {"args": [2000], "expected": []},
            {"args": [3000], "expected": []},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def rand10(self):
        while True:
            idx = (rand7() - 1) * 7 + rand7()
            if idx <= 40:
                return (idx - 1) % 10 + 1
""",
                "acm": """import sys
import random

rng = random.Random(20261226)
def rand7():
    return rng.randint(1, 7)

def rand10():
    while True:
        idx = (rand7() - 1) * 7 + rand7()
        if idx <= 40:
            return (idx - 1) % 10 + 1

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    print(' '.join(str(rand10()) for _ in range(n)))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int rand10() {
        while (true) {
            int idx = (rand7() - 1) * 7 + rand7();
            if (idx <= 40) return (idx - 1) % 10 + 1;
        }
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

static uint64_t rng_state = 20261226ULL;
int rand7() {
    rng_state = rng_state * 6364136223846793005ULL + 1442695040888963407ULL;
    return (int)(((rng_state >> 32) % 7ULL) + 1ULL);
}
int rand10() {
    while (true) {
        int idx = (rand7() - 1) * 7 + rand7();
        if (idx <= 40) return (idx - 1) % 10 + 1;
    }
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    for (int i = 0; i < n; i++) {
        if (i) cout << ' ';
        cout << rand10();
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """int rand10(void) {
    while (1) {
        int idx = (rand7() - 1) * 7 + rand7();
        if (idx <= 40) return (idx - 1) % 10 + 1;
    }
}
""",
        },
    },
    {
        "id": 122,
        "slug": "best-time-to-buy-and-sell-stock-ii",
        "title": "买卖股票的最佳时机 II",
        "difficulty": "MEDIUM",
        "category": "贪心算法",
        "vsCategory": "贪心 (Greedy)",
        "topic": "贪心",
        "desc": "给你一个整数数组 prices，其中 prices[i] 表示某支股票第 i 天的价格。在每一天，你可以决定是否购买和/或出售股票，但最多只能持有一股。返回你能获得的最大利润。",
        "acmInput": "第一行一个整数 n。\n第二行 n 个空格分隔的整数表示 prices。",
        "acmOutput": "输出一个整数，表示最大利润。",
        "judge": "tokens",
        "explain": "贪心：不限交易次数时，累加所有相邻两天的正差价 max(0, prices[i] - prices[i-1]) 即为最大利润。\n时间 O(n)，空间 O(1)。",
        "constraints": "1 <= n <= 3 * 10^4；0 <= prices[i] <= 10^4",
        "idea": [
            "任何上升段 [l, r] 的收益 prices[r] - prices[l] 等价于每天正涨幅之和。",
            "因此只需累加所有 prices[i] > prices[i-1] 的差值。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "maxProfit",
            "params": [{"name": "prices", "type": "int[]", "desc": "每日股价数组"}],
            "returns": "int",
            "returnsDesc": "最大利润",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "6\n7 1 5 3 6 4\n", "output": "7\n"},
            {"input": "5\n1 2 3 4 5\n", "output": "4\n"},
            {"input": "5\n7 6 4 3 1\n", "output": "0\n"},
            {"input": "1\n10\n", "output": "0\n"},
            {"input": "4\n2 2 5 5\n", "output": "3\n"},
        ],
        "coreTests": [
            {"args": [[7, 1, 5, 3, 6, 4]], "expected": 7},
            {"args": [[1, 2, 3, 4, 5]], "expected": 4},
            {"args": [[7, 6, 4, 3, 1]], "expected": 0},
            {"args": [[10]], "expected": 0},
            {"args": [[2, 2, 5, 5]], "expected": 3},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def maxProfit(self, prices):
        return sum(max(0, prices[i] - prices[i - 1]) for i in range(1, len(prices)))
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    prices = [int(x) for x in data[1:1 + n]]
    print(sum(max(0, prices[i] - prices[i - 1]) for i in range(1, n)))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int maxProfit(vector<int>& prices) {
        int ans = 0;
        for (size_t i = 1; i < prices.size(); i++) {
            if (prices[i] > prices[i - 1]) ans += prices[i] - prices[i - 1];
        }
        return ans;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> p(n);
    for (int i = 0; i < n; i++) cin >> p[i];
    int ans = 0;
    for (int i = 1; i < n; i++) if (p[i] > p[i - 1]) ans += p[i] - p[i - 1];
    cout << ans << '\\n';
    return 0;
}
""",
            },
            "c": """int maxProfit(int* prices, int pricesSize) {
    int ans = 0;
    for (int i = 1; i < pricesSize; i++) {
        if (prices[i] > prices[i - 1]) ans += prices[i] - prices[i - 1];
    }
    return ans;
}
""",
        },
    },
    {
        "id": 110,
        "slug": "balanced-binary-tree",
        "title": "平衡二叉树",
        "difficulty": "EASY",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/DFS",
        "desc": "给定一个二叉树，判断它是否是高度平衡的二叉树（每个节点的左右两个子树的高度差的绝对值不超过 1）。",
        "acmInput": "一行输入二叉树的层序序列，空格分隔，空节点用 null 表示；空树输入 EMPTY。",
        "acmOutput": "输出 true 或 false。",
        "judge": "tokens",
        "explain": "自底向上后序 DFS：返回子树高度，一旦发现某子树不平衡就返回 -1 提前剪枝。\n时间 O(n)，空间 O(h)。",
        "constraints": "节点数 [0, 5000]；-10^4 <= Node.val <= 10^4",
        "idea": [
            "定义 height(node) 返回平衡子树的高度，不平衡返回 -1。",
            "分别求左右子树高度 lh、rh；若任一为 -1 或 |lh - rh| > 1 返回 -1。",
            "最终判断 height(root) != -1。",
        ],
        "complexity": "时间 O(n)，空间 O(h)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "isBalanced",
            "params": [{"name": "root", "type": "tree", "desc": "二叉树根节点"}],
            "returns": "bool",
            "returnsDesc": "是否平衡",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "3 9 20 null null 15 7\n", "output": "true\n"},
            {"input": "1 2 2 3 3 null null 4 4\n", "output": "false\n"},
            {"input": "EMPTY\n", "output": "true\n"},
            {"input": "1 2 null 3\n", "output": "false\n"},
            {"input": "1 2 3 4 5 6\n", "output": "true\n"},
        ],
        "coreTests": [
            {"args": ["tree:[3,9,20,null,null,15,7]"], "expected": True},
            {"args": ["tree:[1,2,2,3,3,null,null,4,4]"], "expected": False},
            {"args": ["tree:[]"], "expected": True},
            {"args": ["tree:[1,2,null,3]"], "expected": False},
            {"args": ["tree:[1,2,3,4,5,6]"], "expected": True},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def isBalanced(self, root):
        def h(node):
            if not node:
                return 0
            lh = h(node.left)
            if lh == -1:
                return -1
            rh = h(node.right)
            if rh == -1 or abs(lh - rh) > 1:
                return -1
            return max(lh, rh) + 1
        return h(root) != -1
""",
                "acm": """import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

def main():
    tok = sys.stdin.read().split()
    if not tok or tok[0] in ('EMPTY', 'null'):
        print('true'); return
    root = TreeNode(int(tok[0]))
    q = deque([root]); i = 1
    while q and i < len(tok):
        cur = q.popleft()
        if i < len(tok) and tok[i] != 'null':
            cur.left = TreeNode(int(tok[i])); q.append(cur.left)
        i += 1
        if i < len(tok) and tok[i] != 'null':
            cur.right = TreeNode(int(tok[i])); q.append(cur.right)
        i += 1
    def h(node):
        if not node: return 0
        lh = h(node.left)
        if lh == -1: return -1
        rh = h(node.right)
        if rh == -1 or abs(lh - rh) > 1: return -1
        return max(lh, rh) + 1
    print('true' if h(root) != -1 else 'false')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
    int h(TreeNode* node) {
        if (!node) return 0;
        int lh = h(node->left);
        if (lh == -1) return -1;
        int rh = h(node->right);
        if (rh == -1 || abs(lh - rh) > 1) return -1;
        return max(lh, rh) + 1;
    }
public:
    bool isBalanced(TreeNode* root) {
        return h(root) != -1;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

struct Node { int val; Node *left = nullptr, *right = nullptr; Node(int v): val(v) {} };
int h(Node* node) {
    if (!node) return 0;
    int lh = h(node->left);
    if (lh == -1) return -1;
    int rh = h(node->right);
    if (rh == -1 || abs(lh - rh) > 1) return -1;
    return max(lh, rh) + 1;
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    vector<string> tok; string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "EMPTY" || tok[0] == "null") { cout << "true\\n"; return 0; }
    Node* root = new Node(stoi(tok[0]));
    queue<Node*> q; q.push(root);
    size_t i = 1;
    while (!q.empty() && i < tok.size()) {
        Node* cur = q.front(); q.pop();
        if (i < tok.size() && tok[i] != "null") { cur->left = new Node(stoi(tok[i])); q.push(cur->left); }
        i++;
        if (i < tok.size() && tok[i] != "null") { cur->right = new Node(stoi(tok[i])); q.push(cur->right); }
        i++;
    }
    cout << (h(root) != -1 ? "true" : "false") << '\\n';
    return 0;
}
""",
            },
            "c": """static int bal_h(struct TreeNode* node) {
    if (!node) return 0;
    int lh = bal_h(node->left);
    if (lh == -1) return -1;
    int rh = bal_h(node->right);
    if (rh == -1 || abs(lh - rh) > 1) return -1;
    return (lh > rh ? lh : rh) + 1;
}

bool isBalanced(struct TreeNode* root) {
    return bal_h(root) != -1;
}
""",
        },
    },
    {
        "id": 221,
        "slug": "maximal-square",
        "title": "最大正方形",
        "difficulty": "MEDIUM",
        "category": "多维动态规划",
        "vsCategory": "多维动态规划 (Multi-dimensional DP)",
        "topic": "动态规划/矩阵",
        "desc": "在一个由 '0' 和 '1' 组成的二维矩阵内，找到只包含 '1' 的最大正方形，并返回其面积。",
        "acmInput": "第一行两个整数 m 和 n。\n接下来 m 行每行一个长度为 n 的 01 字符串。",
        "acmOutput": "输出一个整数，表示最大正方形的面积。",
        "judge": "tokens",
        "explain": "二维 DP：dp[i][j] 表示以 (i,j) 为右下角的最大全 1 正方形边长，当 matrix[i][j]=='1' 时等于 min(左, 上, 左上) + 1。\n时间 O(m * n)，空间 O(m * n)。",
        "constraints": "1 <= m, n <= 300；matrix[i][j] 为 '0' 或 '1'",
        "idea": [
            "定义 dp[i+1][j+1] 为以 (i, j) 为右下角的最大正方形边长。",
            "若 matrix[i][j] == '1'，则 dp[i+1][j+1] = min(dp[i][j], dp[i][j+1], dp[i+1][j]) + 1。",
            "维护最大边长 side，最终返回 side * side。",
        ],
        "complexity": "时间 O(m * n)，空间 O(m * n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "maximalSquare",
            "params": [{"name": "matrix", "type": "grid", "desc": "0/1 字符二维网格"}],
            "returns": "int",
            "returnsDesc": "最大正方形面积",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "4 5\n10100\n10111\n11111\n10010\n", "output": "4\n"},
            {"input": "2 2\n01\n10\n", "output": "1\n"},
            {"input": "1 1\n0\n", "output": "0\n"},
            {"input": "3 3\n111\n111\n111\n", "output": "9\n"},
            {"input": "2 4\n1110\n1110\n", "output": "4\n"},
        ],
        "coreTests": [
            {"args": ['grid:[["1","0","1","0","0"],["1","0","1","1","1"],["1","1","1","1","1"],["1","0","0","1","0"]]'], "expected": 4},
            {"args": ['grid:[["0","1"],["1","0"]]'], "expected": 1},
            {"args": ['grid:[["0"]]'], "expected": 0},
            {"args": ['grid:[["1","1","1"],["1","1","1"],["1","1","1"]]'], "expected": 9},
            {"args": ['grid:[["1","1","1","0"],["1","1","1","0"]]'], "expected": 4},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def maximalSquare(self, matrix):
        m, n = len(matrix), len(matrix[0])
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        best = 0
        for i in range(m):
            for j in range(n):
                if matrix[i][j] == '1':
                    dp[i + 1][j + 1] = min(dp[i][j], dp[i][j + 1], dp[i + 1][j]) + 1
                    if dp[i + 1][j + 1] > best:
                        best = dp[i + 1][j + 1]
        return best * best
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    m, n = int(data[0]), int(data[1])
    rows = data[2:2 + m]
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    best = 0
    for i in range(m):
        for j in range(n):
            if rows[i][j] == '1':
                dp[i + 1][j + 1] = min(dp[i][j], dp[i][j + 1], dp[i + 1][j]) + 1
                if dp[i + 1][j + 1] > best:
                    best = dp[i + 1][j + 1]
    print(best * best)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int maximalSquare(vector<vector<char>>& matrix) {
        int m = (int)matrix.size(), n = (int)matrix[0].size(), best = 0;
        vector<vector<int>> dp(m + 1, vector<int>(n + 1, 0));
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (matrix[i][j] == '1') {
                    dp[i + 1][j + 1] = min({dp[i][j], dp[i][j + 1], dp[i + 1][j]}) + 1;
                    best = max(best, dp[i + 1][j + 1]);
                }
            }
        }
        return best * best;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m, n;
    if (!(cin >> m >> n)) return 0;
    vector<string> rows(m);
    for (int i = 0; i < m; i++) cin >> rows[i];
    vector<vector<int>> dp(m + 1, vector<int>(n + 1, 0));
    int best = 0;
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (rows[i][j] == '1') {
                dp[i + 1][j + 1] = min({dp[i][j], dp[i][j + 1], dp[i + 1][j]}) + 1;
                best = max(best, dp[i + 1][j + 1]);
            }
        }
    }
    cout << best * best << '\\n';
    return 0;
}
""",
            },
            "c": """int maximalSquare(char** matrix, int matrixSize, int* matrixColSize) {
    int m = matrixSize, n = matrixColSize[0], best = 0;
    int* prev = (int*)calloc((size_t)(n + 1), sizeof(int));
    int* cur = (int*)calloc((size_t)(n + 1), sizeof(int));
    for (int i = 0; i < m; i++) {
        cur[0] = 0;
        for (int j = 0; j < n; j++) {
            if (matrix[i][j] == '1') {
                int mn = prev[j] < prev[j + 1] ? prev[j] : prev[j + 1];
                if (cur[j] < mn) mn = cur[j];
                cur[j + 1] = mn + 1;
                if (cur[j + 1] > best) best = cur[j + 1];
            } else {
                cur[j + 1] = 0;
            }
        }
        int* t = prev; prev = cur; cur = t;
    }
    free(prev); free(cur);
    return best * best;
}
""",
        },
    },
    {
        "id": 179,
        "slug": "largest-number",
        "title": "最大数",
        "difficulty": "MEDIUM",
        "category": "贪心算法",
        "vsCategory": "贪心 (Greedy)",
        "topic": "贪心/排序",
        "desc": "给定一组非负整数 nums，重新排列每个数的顺序（每个数不可拆分）使之组成一个最大的整数。结果可能非常大，以字符串形式返回。",
        "acmInput": "第一行一个整数 n。\n第二行 n 个非负整数表示 nums。",
        "acmOutput": "输出一行字符串，表示能组成的最大数。",
        "judge": "tokens",
        "explain": "自定义排序：把数字转成字符串，按 a+b > b+a 的顺序降序排列。若首位为 '0' 则全为 0，直接返回 \"0\"。\n时间 O(n log n · k)，空间 O(n · k)。",
        "constraints": "1 <= n <= 100；0 <= nums[i] <= 10^9",
        "idea": [
            "将每个整数转为字符串，比较拼接结果 a+b 与 b+a 的字典序。",
            "按降序排列后直接拼接。",
            "注意全 0 用例如 [0, 0] 必须返回 \"0\" 而非 \"00\"。",
        ],
        "complexity": "时间 O(n log n · k)，空间 O(n · k)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "largestNumber",
            "params": [{"name": "nums", "type": "int[]", "desc": "非负整数数组"}],
            "returns": "string",
            "returnsDesc": "最大整数字符串",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "2\n10 2\n", "output": "210\n"},
            {"input": "5\n3 30 34 5 9\n", "output": "9534330\n"},
            {"input": "2\n0 0\n", "output": "0\n"},
            {"input": "1\n1\n", "output": "1\n"},
            {"input": "3\n34323 3432\n", "output": "343234323\n"},
        ],
        "coreTests": [
            {"args": [[10, 2]], "expected": "210"},
            {"args": [[3, 30, 34, 5, 9]], "expected": "9534330"},
            {"args": [[0, 0]], "expected": "0"},
            {"args": [[1]], "expected": "1"},
            {"args": [[34323, 3432]], "expected": "343234323"},
        ],
        "solutions": {
            "python3": {
                "core": """from functools import cmp_to_key

class Solution:
    def largestNumber(self, nums):
        strs = [str(x) for x in nums]
        strs.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
        if strs[0] == '0':
            return '0'
        return ''.join(strs)
""",
                "acm": """import sys
from functools import cmp_to_key

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    strs = data[1:1 + n]
    strs.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
    print('0' if not strs or strs[0] == '0' else ''.join(strs))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    string largestNumber(vector<int>& nums) {
        vector<string> s;
        for (int x : nums) s.push_back(to_string(x));
        sort(s.begin(), s.end(), [](const string& a, const string& b) {
            return a + b > b + a;
        });
        if (s[0] == "0") return "0";
        string res;
        for (auto& w : s) res += w;
        return res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<string> s(n);
    for (int i = 0; i < n; i++) cin >> s[i];
    sort(s.begin(), s.end(), [](const string& a, const string& b) {
        return a + b > b + a;
    });
    if (s.empty() || s[0] == "0") { cout << "0\\n"; return 0; }
    for (auto& w : s) cout << w;
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """static int cmp_largest(const void* a, const void* b) {
    const char* x = *(const char* const*)a;
    const char* y = *(const char* const*)b;
    char xy[32], yx[32];
    strcpy(xy, x); strcat(xy, y);
    strcpy(yx, y); strcat(yx, x);
    return strcmp(yx, xy);
}

char* largestNumber(int* nums, int numsSize) {
    char** strs = (char**)malloc((size_t)numsSize * sizeof(char*));
    int total = 0;
    for (int i = 0; i < numsSize; i++) {
        strs[i] = (char*)malloc(16);
        sprintf(strs[i], "%d", nums[i]);
        total += (int)strlen(strs[i]);
    }
    qsort(strs, (size_t)numsSize, sizeof(char*), cmp_largest);
    char* res = (char*)malloc((size_t)(total + 2));
    if (strs[0][0] == '0') {
        strcpy(res, "0");
    } else {
        res[0] = '\\0';
        for (int i = 0; i < numsSize; i++) strcat(res, strs[i]);
    }
    for (int i = 0; i < numsSize; i++) free(strs[i]);
    free(strs);
    return res;
}
""",
        },
    },
    {
        "id": 14,
        "slug": "longest-common-prefix",
        "title": "最长公共前缀",
        "difficulty": "EASY",
        "category": "普通数组",
        "vsCategory": "数组 (Array)",
        "topic": "字符串/数组",
        "desc": "编写一个函数来查找字符串数组中的最长公共前缀。如果不存在公共前缀，返回空字符串 \"\"。",
        "acmInput": "第一行一个整数 n。\n第二行 n 个空格分隔的字符串。",
        "acmOutput": "输出最长公共前缀字符串；若为空输出 EMPTY。",
        "judge": "tokens",
        "explain": "纵向扫描：枚举第一个字符串的下标 i，检查其余每个字符串的第 i 位是否一致，遇到不一致或越界即返回前缀。\n时间 O(S)，S 为字符总数；空间 O(1)。",
        "constraints": "1 <= strs.length <= 200；0 <= strs[i].length <= 200",
        "idea": [
            "以 strs[0] 为基准，逐列对比所有字符串的相同位置。",
            "遇到长度不足或字符不同的位置立即截取并返回 strs[0][:i]。",
        ],
        "complexity": "时间 O(S)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "longestCommonPrefix",
            "params": [{"name": "strs", "type": "string[]", "desc": "字符串数组"}],
            "returns": "string",
            "returnsDesc": "最长公共前缀",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "3\nflower flow flight\n", "output": "fl\n"},
            {"input": "3\ndog racecar car\n", "output": "EMPTY\n"},
            {"input": "1\nalone\n", "output": "alone\n"},
            {"input": "3\ninterstellar internet internal\n", "output": "inter\n"},
            {"input": "2\nab a\n", "output": "a\n"},
        ],
        "coreTests": [
            {"args": [["flower", "flow", "flight"]], "expected": "fl"},
            {"args": [["dog", "racecar", "car"]], "expected": ""},
            {"args": [["alone"]], "expected": "alone"},
            {"args": [["interstellar", "internet", "internal"]], "expected": "inter"},
            {"args": [["ab", "a"]], "expected": "a"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def longestCommonPrefix(self, strs):
        if not strs:
            return ''
        first = strs[0]
        for i, ch in enumerate(first):
            for s in strs[1:]:
                if i >= len(s) or s[i] != ch:
                    return first[:i]
        return first
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    strs = data[1:1 + n]
    if not strs:
        print('EMPTY'); return
    first = strs[0]
    for i, ch in enumerate(first):
        for s in strs[1:]:
            if i >= len(s) or s[i] != ch:
                print(first[:i] if i > 0 else 'EMPTY')
                return
    print(first if first else 'EMPTY')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    string longestCommonPrefix(vector<string>& strs) {
        if (strs.empty()) return "";
        for (size_t i = 0; i < strs[0].size(); i++) {
            char c = strs[0][i];
            for (size_t k = 1; k < strs.size(); k++) {
                if (i >= strs[k].size() || strs[k][i] != c) return strs[0].substr(0, i);
            }
        }
        return strs[0];
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<string> s(n);
    for (int i = 0; i < n; i++) cin >> s[i];
    string ans = s[0];
    for (size_t i = 0; i < s[0].size(); i++) {
        for (int k = 1; k < n; k++) {
            if (i >= s[k].size() || s[k][i] != s[0][i]) {
                ans = s[0].substr(0, i);
                cout << (ans.empty() ? "EMPTY" : ans) << '\\n';
                return 0;
            }
        }
    }
    cout << (ans.empty() ? "EMPTY" : ans) << '\\n';
    return 0;
}
""",
            },
            "c": """char* longestCommonPrefix(char** strs, int strsSize) {
    if (strsSize == 0) {
        char* e = (char*)malloc(1); e[0] = '\\0'; return e;
    }
    int len = (int)strlen(strs[0]);
    int prefix = len;
    for (int i = 0; i < len; i++) {
        for (int k = 1; k < strsSize; k++) {
            if (strs[k][i] != strs[0][i]) { prefix = i; goto done; }
        }
    }
done:;
    char* res = (char*)malloc((size_t)(prefix + 1));
    memcpy(res, strs[0], (size_t)prefix);
    res[prefix] = '\\0';
    return res;
}
""",
        },
    },
    {
        "id": 662,
        "slug": "maximum-width-of-binary-tree",
        "title": "二叉树最大宽度",
        "difficulty": "MEDIUM",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/BFS",
        "desc": "给你一棵二叉树的根节点 root，返回树的最大宽度。每一层的宽度被定义为该层最左和最右的非空节点之间的长度（计入两者之间原本应该存在的空节点）。",
        "acmInput": "一行输入二叉树的层序序列，空格分隔，空节点用 null 表示。",
        "acmOutput": "输出一个整数，表示最大宽度。",
        "judge": "tokens",
        "explain": "BFS 同时记录节点在完全二叉树中的编号（左 2*idx、右 2*idx+1），每层减去该层首节点编号归一化避免溢出。\n时间 O(n)，空间 O(n)。",
        "constraints": "节点数 [1, 3000]；-100 <= Node.val <= 100",
        "idea": [
            "队列中存储 (node, index)，根节点编号 0，左孩子 2*i，右孩子 2*i+1。",
            "每层宽度为 last - first + 1。",
            "每层将编号减去 first 归零，可防止深链场景下编号溢出 64 位整数。",
        ],
        "complexity": "时间 O(n)，空间 O(n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "widthOfBinaryTree",
            "params": [{"name": "root", "type": "tree", "desc": "二叉树根节点"}],
            "returns": "int",
            "returnsDesc": "最大宽度",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "1 3 2 5 3 null 9\n", "output": "4\n"},
            {"input": "1 3 2 5 null null 9 6 null 7\n", "output": "7\n"},
            {"input": "1 3 2 5\n", "output": "2\n"},
            {"input": "1\n", "output": "1\n"},
            {"input": "1 2 null 3 null 4\n", "output": "1\n"},
        ],
        "coreTests": [
            {"args": ["tree:[1,3,2,5,3,null,9]"], "expected": 4},
            {"args": ["tree:[1,3,2,5,null,null,9,6,null,7]"], "expected": 7},
            {"args": ["tree:[1,3,2,5]"], "expected": 2},
            {"args": ["tree:[1]"], "expected": 1},
            {"args": ["tree:[1,2,null,3,null,4]"], "expected": 1},
        ],
        "solutions": {
            "python3": {
                "core": """from collections import deque

class Solution:
    def widthOfBinaryTree(self, root):
        if not root:
            return 0
        q = deque([(root, 0)])
        best = 0
        while q:
            base = q[0][1]
            width = q[-1][1] - base + 1
            if width > best:
                best = width
            for _ in range(len(q)):
                node, idx = q.popleft()
                idx -= base
                if node.left:
                    q.append((node.left, idx * 2))
                if node.right:
                    q.append((node.right, idx * 2 + 1))
        return best
""",
                "acm": """import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

def main():
    tok = sys.stdin.read().split()
    if not tok or tok[0] == 'null':
        print(0); return
    root = TreeNode(int(tok[0]))
    q = deque([root]); i = 1
    while q and i < len(tok):
        cur = q.popleft()
        if i < len(tok) and tok[i] != 'null':
            cur.left = TreeNode(int(tok[i])); q.append(cur.left)
        i += 1
        if i < len(tok) and tok[i] != 'null':
            cur.right = TreeNode(int(tok[i])); q.append(cur.right)
        i += 1
    bfs = deque([(root, 0)]); best = 0
    while bfs:
        base = bfs[0][1]
        best = max(best, bfs[-1][1] - base + 1)
        for _ in range(len(bfs)):
            node, idx = bfs.popleft()
            idx -= base
            if node.left: bfs.append((node.left, idx * 2))
            if node.right: bfs.append((node.right, idx * 2 + 1))
    print(best)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int widthOfBinaryTree(TreeNode* root) {
        if (!root) return 0;
        queue<pair<TreeNode*, unsigned long long>> q;
        q.push({root, 0});
        unsigned long long best = 0;
        while (!q.empty()) {
            int sz = (int)q.size();
            unsigned long long base = q.front().second, last = base;
            for (int i = 0; i < sz; i++) {
                auto [node, idx] = q.front(); q.pop();
                unsigned long long cur = idx - base;
                last = idx;
                if (node->left) q.push({node->left, cur * 2});
                if (node->right) q.push({node->right, cur * 2 + 1});
            }
            best = max(best, last - base + 1);
        }
        return (int)best;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

struct Node { int val; Node *left = nullptr, *right = nullptr; Node(int v): val(v) {} };
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    vector<string> tok; string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "null") { cout << 0 << '\\n'; return 0; }
    Node* root = new Node(stoi(tok[0]));
    queue<Node*> bq; bq.push(root);
    size_t i = 1;
    while (!bq.empty() && i < tok.size()) {
        Node* cur = bq.front(); bq.pop();
        if (i < tok.size() && tok[i] != "null") { cur->left = new Node(stoi(tok[i])); bq.push(cur->left); }
        i++;
        if (i < tok.size() && tok[i] != "null") { cur->right = new Node(stoi(tok[i])); bq.push(cur->right); }
        i++;
    }
    queue<pair<Node*, unsigned long long>> q;
    q.push({root, 0});
    unsigned long long best = 0;
    while (!q.empty()) {
        int sz = (int)q.size();
        unsigned long long base = q.front().second, last = base;
        for (int k = 0; k < sz; k++) {
            auto [node, idx] = q.front(); q.pop();
            unsigned long long cur = idx - base;
            last = idx;
            if (node->left) q.push({node->left, cur * 2});
            if (node->right) q.push({node->right, cur * 2 + 1});
        }
        best = max(best, last - base + 1);
    }
    cout << best << '\\n';
    return 0;
}
""",
            },
            "c": """int widthOfBinaryTree(struct TreeNode* root) {
    if (!root) return 0;
    struct TreeNode* qn[3005];
    unsigned long long qi[3005];
    int head = 0, tail = 0;
    qn[tail] = root; qi[tail++] = 0;
    unsigned long long best = 0;
    while (head < tail) {
        int sz = tail - head;
        unsigned long long base = qi[head], last = base;
        for (int i = 0; i < sz; i++) {
            struct TreeNode* node = qn[head];
            unsigned long long idx = qi[head++];
            unsigned long long cur = idx - base;
            last = idx;
            if (node->left) { qn[tail] = node->left; qi[tail++] = cur * 2; }
            if (node->right) { qn[tail] = node->right; qi[tail++] = cur * 2 + 1; }
        }
        if (last - base + 1 > best) best = last - base + 1;
    }
    return (int)best;
}
""",
        },
    },
    {
        "id": 144,
        "slug": "binary-tree-preorder-traversal",
        "title": "二叉树的前序遍历",
        "difficulty": "EASY",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/DFS",
        "desc": "给你二叉树的根节点 root，返回它节点值的前序遍历（根 → 左 → 右）。",
        "acmInput": "一行输入二叉树的层序序列，空格分隔，空节点用 null 表示；空树输入 EMPTY。",
        "acmOutput": "输出一行前序遍历结果，空格分隔；空树输出 EMPTY。",
        "judge": "tokens",
        "explain": "递归或显式栈（先压右再压左）即可实现前序遍历。\n时间 O(n)，空间 O(n)。",
        "constraints": "节点数 [0, 100]；-100 <= Node.val <= 100",
        "idea": [
            "访问顺序固定为：根节点 → 左子树 → 右子树。",
            "迭代实现时用栈，每次弹出当前节点并记录值，然后先压入右孩子再压入左孩子。",
        ],
        "complexity": "时间 O(n)，空间 O(n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "preorderTraversal",
            "params": [{"name": "root", "type": "tree", "desc": "二叉树根节点"}],
            "returns": "int[]",
            "returnsDesc": "前序遍历数组",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "1 null 2 3\n", "output": "1 2 3\n"},
            {"input": "EMPTY\n", "output": "EMPTY\n"},
            {"input": "1\n", "output": "1\n"},
            {"input": "1 2 3 4 5 6 7\n", "output": "1 2 4 5 3 6 7\n"},
            {"input": "3 9 20 null null 15 7\n", "output": "3 9 20 15 7\n"},
        ],
        "coreTests": [
            {"args": ["tree:[1,null,2,3]"], "expected": [1, 2, 3]},
            {"args": ["tree:[]"], "expected": []},
            {"args": ["tree:[1]"], "expected": [1]},
            {"args": ["tree:[1,2,3,4,5,6,7]"], "expected": [1, 2, 4, 5, 3, 6, 7]},
            {"args": ["tree:[3,9,20,null,null,15,7]"], "expected": [3, 9, 20, 15, 7]},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def preorderTraversal(self, root):
        if not root:
            return []
        res, st = [], [root]
        while st:
            node = st.pop()
            res.append(node.val)
            if node.right:
                st.append(node.right)
            if node.left:
                st.append(node.left)
        return res
""",
                "acm": """import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

def main():
    tok = sys.stdin.read().split()
    if not tok or tok[0] in ('EMPTY', 'null'):
        print('EMPTY'); return
    root = TreeNode(int(tok[0]))
    q = deque([root]); i = 1
    while q and i < len(tok):
        cur = q.popleft()
        if i < len(tok) and tok[i] != 'null':
            cur.left = TreeNode(int(tok[i])); q.append(cur.left)
        i += 1
        if i < len(tok) and tok[i] != 'null':
            cur.right = TreeNode(int(tok[i])); q.append(cur.right)
        i += 1
    res, st = [], [root]
    while st:
        node = st.pop()
        res.append(str(node.val))
        if node.right: st.append(node.right)
        if node.left: st.append(node.left)
    print(' '.join(res))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    vector<int> preorderTraversal(TreeNode* root) {
        if (!root) return {};
        vector<int> res;
        vector<TreeNode*> st = {root};
        while (!st.empty()) {
            TreeNode* node = st.back(); st.pop_back();
            res.push_back(node->val);
            if (node->right) st.push_back(node->right);
            if (node->left) st.push_back(node->left);
        }
        return res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

struct Node { int val; Node *left = nullptr, *right = nullptr; Node(int v): val(v) {} };
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    vector<string> tok; string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "EMPTY" || tok[0] == "null") { cout << "EMPTY\\n"; return 0; }
    Node* root = new Node(stoi(tok[0]));
    queue<Node*> q; q.push(root);
    size_t i = 1;
    while (!q.empty() && i < tok.size()) {
        Node* cur = q.front(); q.pop();
        if (i < tok.size() && tok[i] != "null") { cur->left = new Node(stoi(tok[i])); q.push(cur->left); }
        i++;
        if (i < tok.size() && tok[i] != "null") { cur->right = new Node(stoi(tok[i])); q.push(cur->right); }
        i++;
    }
    vector<Node*> st = {root};
    bool first = true;
    while (!st.empty()) {
        Node* node = st.back(); st.pop_back();
        if (!first) cout << ' ';
        cout << node->val;
        first = false;
        if (node->right) st.push_back(node->right);
        if (node->left) st.push_back(node->left);
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """int* preorderTraversal(struct TreeNode* root, int* returnSize) {
    *returnSize = 0;
    if (!root) return NULL;
    int* res = (int*)malloc(105 * sizeof(int));
    struct TreeNode* st[105];
    int top = 0;
    st[top++] = root;
    while (top > 0) {
        struct TreeNode* node = st[--top];
        res[(*returnSize)++] = node->val;
        if (node->right) st[top++] = node->right;
        if (node->left) st[top++] = node->left;
    }
    return res;
}
""",
        },
    },
    {
        "id": 162,
        "slug": "find-peak-element",
        "title": "寻找峰值",
        "difficulty": "MEDIUM",
        "category": "二分查找",
        "vsCategory": "二分查找 (Binary Search)",
        "topic": "二分",
        "desc": "峰值元素是指其值严格大于左右相邻值的元素。给你一个整数数组 nums（nums[i] != nums[i+1]），假设边界外为负无穷，找到任意一个峰值元素并返回其索引。",
        "acmInput": "第一行一个整数 n。\n第二行 n 个空格分隔的整数表示 nums。",
        "acmOutput": "输出任意一个合法峰值的下标。",
        "judge": "peak-index",
        "explain": "爬坡二分：比较 nums[mid] 与 nums[mid+1]，若 nums[mid] < nums[mid+1] 则右侧必有峰值（l=mid+1），否则左侧含 mid 必有峰值（r=mid）。\n时间 O(log n)，空间 O(1)。",
        "constraints": "1 <= n <= 1000；相邻元素不相等",
        "idea": [
            "设闭区间 [l, r]，循环条件 l < r。",
            "若 nums[mid] < nums[mid+1]，说明处于上坡，峰值必在 [mid+1, r]；否则在 [l, mid]。",
            "收敛时 l == r 即为一个合法峰值下标。",
        ],
        "complexity": "时间 O(log n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "findPeakElement",
            "params": [{"name": "nums", "type": "int[]", "desc": "整数数组"}],
            "returns": "int",
            "returnsDesc": "任意一个峰值下标",
            "mutates": -1,
            "comparison": "peak-index",
        },
        "acmTests": [
            {"input": "4\n1 2 3 1\n", "output": "2\n"},
            {"input": "7\n1 2 1 3 5 6 4\n", "output": "5\n"},
            {"input": "1\n1\n", "output": "0\n"},
            {"input": "2\n2 1\n", "output": "0\n"},
            {"input": "3\n1 2 3\n", "output": "2\n"},
        ],
        "coreTests": [
            {"args": [[1, 2, 3, 1]], "expected": 2},
            {"args": [[1, 2, 1, 3, 5, 6, 4]], "expected": 5},
            {"args": [[1]], "expected": 0},
            {"args": [[2, 1]], "expected": 0},
            {"args": [[1, 2, 3]], "expected": 2},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def findPeakElement(self, nums):
        l, r = 0, len(nums) - 1
        while l < r:
            mid = (l + r) // 2
            if nums[mid] < nums[mid + 1]:
                l = mid + 1
            else:
                r = mid
        return l
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    nums = [int(x) for x in data[1:1 + n]]
    l, r = 0, n - 1
    while l < r:
        mid = (l + r) // 2
        if nums[mid] < nums[mid + 1]:
            l = mid + 1
        else:
            r = mid
    print(l)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int findPeakElement(vector<int>& nums) {
        int l = 0, r = (int)nums.size() - 1;
        while (l < r) {
            int mid = l + (r - l) / 2;
            if (nums[mid] < nums[mid + 1]) l = mid + 1;
            else r = mid;
        }
        return l;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    int l = 0, r = n - 1;
    while (l < r) {
        int mid = l + (r - l) / 2;
        if (a[mid] < a[mid + 1]) l = mid + 1;
        else r = mid;
    }
    cout << l << '\\n';
    return 0;
}
""",
            },
            "c": """int findPeakElement(int* nums, int numsSize) {
    int l = 0, r = numsSize - 1;
    while (l < r) {
        int mid = l + (r - l) / 2;
        if (nums[mid] < nums[mid + 1]) l = mid + 1;
        else r = mid;
    }
    return l;
}
""",
        },
    },
    {
        "id": 113,
        "slug": "path-sum-ii",
        "title": "路径总和 II",
        "difficulty": "MEDIUM",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/回溯",
        "desc": "给你二叉树的根节点 root 和一个整数目标和 targetSum，找出所有从根节点到叶子节点路径总和等于给定目标和的路径。",
        "acmInput": "第一行输入整数 targetSum。\n第二行输入二叉树的层序序列，空格分隔，空节点用 null 表示；空树输入 EMPTY。",
        "acmOutput": "每行输出一条合法路径的节点值，空格分隔（路径顺序不限）；无匹配路径输出 EMPTY。",
        "judge": "unordered-nested",
        "explain": "DFS 回溯：维护当前路径 path 和剩余目标值 rem；到叶子节点且 rem == 0 时记录 path 副本。\n时间 O(n^2)，空间 O(n)。",
        "constraints": "节点数 [0, 5000]；-1000 <= Node.val, targetSum <= 1000",
        "idea": [
            "DFS 遍历每条从根到叶的路径，使用 path 记录当前节点序列。",
            "每次减去当前节点值；到达叶节点且剩余和为 0 时拷贝 path 到结果集。",
            "回溯时弹出 path 末尾节点。",
        ],
        "complexity": "时间 O(n^2)（拷贝路径），递归栈空间 O(h)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "pathSum",
            "params": [
                {"name": "root", "type": "tree", "desc": "二叉树根节点"},
                {"name": "targetSum", "type": "int", "desc": "目标路径和"},
            ],
            "returns": "int[][]",
            "returnsDesc": "所有合法路径列表",
            "mutates": -1,
            "comparison": "unordered-nested",
        },
        "acmTests": [
            {"input": "22\n5 4 8 11 null 13 4 7 2 null null 5 1\n", "output": "5 4 11 2\n5 8 4 5\n"},
            {"input": "5\n1 2 3\n", "output": "EMPTY\n"},
            {"input": "0\nEMPTY\n", "output": "EMPTY\n"},
            {"input": "1\n1\n", "output": "1\n"},
            {"input": "3\n1 2 2\n", "output": "1 2\n1 2\n"},
        ],
        "coreTests": [
            {"args": ["tree:[5,4,8,11,null,13,4,7,2,null,null,5,1]", 22], "expected": [[5, 4, 11, 2], [5, 8, 4, 5]]},
            {"args": ["tree:[1,2,3]", 5], "expected": []},
            {"args": ["tree:[]", 0], "expected": []},
            {"args": ["tree:[1]", 1], "expected": [[1]]},
            {"args": ["tree:[1,2,2]", 3], "expected": [[1, 2], [1, 2]]},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def pathSum(self, root, targetSum):
        res, path = [], []
        def dfs(node, rem):
            if not node:
                return
            path.append(node.val)
            rem -= node.val
            if not node.left and not node.right and rem == 0:
                res.append(path[:])
            else:
                dfs(node.left, rem)
                dfs(node.right, rem)
            path.pop()
        dfs(root, targetSum)
        return res
""",
                "acm": """import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

def main():
    tok = sys.stdin.read().split()
    if not tok:
        return
    target = int(tok[0])
    nodes = tok[1:]
    if not nodes or nodes[0] in ('EMPTY', 'null'):
        print('EMPTY'); return
    root = TreeNode(int(nodes[0]))
    q = deque([root]); i = 1
    while q and i < len(nodes):
        cur = q.popleft()
        if i < len(nodes) and nodes[i] != 'null':
            cur.left = TreeNode(int(nodes[i])); q.append(cur.left)
        i += 1
        if i < len(nodes) and nodes[i] != 'null':
            cur.right = TreeNode(int(nodes[i])); q.append(cur.right)
        i += 1
    res, path = [], []
    def dfs(node, rem):
        if not node: return
        path.append(node.val)
        rem -= node.val
        if not node.left and not node.right and rem == 0:
            res.append(' '.join(map(str, path)))
        else:
            dfs(node.left, rem)
            dfs(node.right, rem)
        path.pop()
    dfs(root, target)
    print('\\n'.join(res) if res else 'EMPTY')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
    void dfs(TreeNode* node, int rem, vector<int>& path, vector<vector<int>>& res) {
        if (!node) return;
        path.push_back(node->val);
        rem -= node->val;
        if (!node->left && !node->right && rem == 0) res.push_back(path);
        else { dfs(node->left, rem, path, res); dfs(node->right, rem, path, res); }
        path.pop_back();
    }
public:
    vector<vector<int>> pathSum(TreeNode* root, int targetSum) {
        vector<int> path;
        vector<vector<int>> res;
        dfs(root, targetSum, path, res);
        return res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

struct Node { int val; Node *left = nullptr, *right = nullptr; Node(int v): val(v) {} };
void dfs(Node* node, int rem, vector<int>& path, vector<vector<int>>& res) {
    if (!node) return;
    path.push_back(node->val);
    rem -= node->val;
    if (!node->left && !node->right && rem == 0) res.push_back(path);
    else { dfs(node->left, rem, path, res); dfs(node->right, rem, path, res); }
    path.pop_back();
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int target;
    if (!(cin >> target)) return 0;
    vector<string> tok; string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "EMPTY" || tok[0] == "null") { cout << "EMPTY\\n"; return 0; }
    Node* root = new Node(stoi(tok[0]));
    queue<Node*> q; q.push(root);
    size_t i = 1;
    while (!q.empty() && i < tok.size()) {
        Node* cur = q.front(); q.pop();
        if (i < tok.size() && tok[i] != "null") { cur->left = new Node(stoi(tok[i])); q.push(cur->left); }
        i++;
        if (i < tok.size() && tok[i] != "null") { cur->right = new Node(stoi(tok[i])); q.push(cur->right); }
        i++;
    }
    vector<int> path; vector<vector<int>> res;
    dfs(root, target, path, res);
    if (res.empty()) cout << "EMPTY\\n";
    else {
        for (auto& p : res) {
            for (size_t k = 0; k < p.size(); k++) { if (k) cout << ' '; cout << p[k]; }
            cout << '\\n';
        }
    }
    return 0;
}
""",
            },
            "c": """static void ps_dfs(struct TreeNode* node, int rem, int* path, int depth, int** res, int* cols, int* rs) {
    if (!node) return;
    path[depth++] = node->val;
    rem -= node->val;
    if (!node->left && !node->right && rem == 0) {
        int* copy = (int*)malloc((size_t)depth * sizeof(int));
        memcpy(copy, path, (size_t)depth * sizeof(int));
        cols[*rs] = depth;
        res[(*rs)++] = copy;
    } else {
        ps_dfs(node->left, rem, path, depth, res, cols, rs);
        ps_dfs(node->right, rem, path, depth, res, cols, rs);
    }
}

int** pathSum(struct TreeNode* root, int targetSum, int* returnSize, int** returnColumnSizes) {
    *returnSize = 0;
    int** res = (int**)malloc(5005 * sizeof(int*));
    int* cols = (int*)malloc(5005 * sizeof(int));
    int path[5005];
    ps_dfs(root, targetSum, path, 0, res, cols, returnSize);
    *returnColumnSizes = cols;
    return res;
}
""",
        },
    },
    {
        "id": 209,
        "slug": "minimum-size-subarray-sum",
        "title": "长度最小的子数组",
        "difficulty": "MEDIUM",
        "category": "滑动窗口",
        "vsCategory": "滑动窗口 (Sliding Window)",
        "topic": "滑动窗口",
        "desc": "给定一个含有 n 个正整数的数组和一个正整数 target，找出该数组中满足其总和大于等于 target 的长度最小的连续子数组，并返回其长度。如果不存在则返回 0。",
        "acmInput": "第一行两个整数 target 和 n。\n第二行 n 个正整数表示 nums。",
        "acmOutput": "输出最小子数组长度，不存在输出 0。",
        "judge": "tokens",
        "explain": "滑动窗口：右指针扩展累加和，当窗口和 >= target 时持续收缩左指针并更新最短长度。\n时间 O(n)，空间 O(1)。",
        "constraints": "1 <= n <= 10^5；1 <= nums[i] <= 10^4；1 <= target <= 10^9",
        "idea": [
            "因为数组元素全为正整数，窗口和随右扩单调增、随左缩单调减。",
            "每次向右加入 nums[r]，只要 sum >= target 就尝试更新最短长度并移除 nums[l]。",
            "若从未满足过条件，返回 0。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "minSubArrayLen",
            "params": [
                {"name": "target", "type": "int", "desc": "目标和"},
                {"name": "nums", "type": "int[]", "desc": "正整数数组"},
            ],
            "returns": "int",
            "returnsDesc": "最短子数组长度",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "7 6\n2 3 1 2 4 3\n", "output": "2\n"},
            {"input": "4 3\n1 4 4\n", "output": "1\n"},
            {"input": "11 8\n1 1 1 1 1 1 1 1\n", "output": "0\n"},
            {"input": "15 5\n1 2 3 4 5\n", "output": "5\n"},
            {"input": "11 5\n1 2 3 4 5\n", "output": "3\n"},
        ],
        "coreTests": [
            {"args": [7, [2, 3, 1, 2, 4, 3]], "expected": 2},
            {"args": [4, [1, 4, 4]], "expected": 1},
            {"args": [11, [1, 1, 1, 1, 1, 1, 1, 1]], "expected": 0},
            {"args": [15, [1, 2, 3, 4, 5]], "expected": 5},
            {"args": [11, [1, 2, 3, 4, 5]], "expected": 3},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def minSubArrayLen(self, target, nums):
        l = s = 0
        ans = len(nums) + 1
        for r, x in enumerate(nums):
            s += x
            while s >= target:
                if r - l + 1 < ans:
                    ans = r - l + 1
                s -= nums[l]
                l += 1
        return 0 if ans > len(nums) else ans
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    target, n = int(data[0]), int(data[1])
    nums = [int(x) for x in data[2:2 + n]]
    l = s = 0
    ans = n + 1
    for r, x in enumerate(nums):
        s += x
        while s >= target:
            ans = min(ans, r - l + 1)
            s -= nums[l]
            l += 1
    print(0 if ans > n else ans)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int minSubArrayLen(int target, vector<int>& nums) {
        int n = (int)nums.size(), l = 0, s = 0, ans = n + 1;
        for (int r = 0; r < n; r++) {
            s += nums[r];
            while (s >= target) {
                ans = min(ans, r - l + 1);
                s -= nums[l++];
            }
        }
        return ans > n ? 0 : ans;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int target, n;
    if (!(cin >> target >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    int l = 0, s = 0, ans = n + 1;
    for (int r = 0; r < n; r++) {
        s += a[r];
        while (s >= target) {
            ans = min(ans, r - l + 1);
            s -= a[l++];
        }
    }
    cout << (ans > n ? 0 : ans) << '\\n';
    return 0;
}
""",
            },
            "c": """int minSubArrayLen(int target, int* nums, int numsSize) {
    int l = 0, s = 0, ans = numsSize + 1;
    for (int r = 0; r < numsSize; r++) {
        s += nums[r];
        while (s >= target) {
            if (r - l + 1 < ans) ans = r - l + 1;
            s -= nums[l++];
        }
    }
    return ans > numsSize ? 0 : ans;
}
""",
        },
    },
    {
        "id": 112,
        "slug": "path-sum",
        "title": "路径总和",
        "difficulty": "EASY",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/DFS",
        "desc": "给你二叉树的根节点 root 和一个表示目标和的整数 targetSum。判断该树中是否存在根节点到叶子节点的路径，这条路径上所有节点值相加等于目标和。",
        "acmInput": "第一行输入整数 targetSum。\n第二行输入二叉树的层序序列，空格分隔，空节点用 null 表示；空树输入 EMPTY。",
        "acmOutput": "输出 true 或 false。",
        "judge": "tokens",
        "explain": "递归 DFS：每到一层将目标值减去当前节点值，若为叶子节点判断剩余值是否恰好等于当前节点值。\n时间 O(n)，空间 O(h)。",
        "constraints": "节点数 [0, 5000]；-1000 <= Node.val, targetSum <= 1000",
        "idea": [
            "空节点直接返回 False。",
            "若是叶子节点，检查 targetSum == node.val。",
            "否则递归检查左子树或右子树是否存在和为 targetSum - node.val 的路径。",
        ],
        "complexity": "时间 O(n)，空间 O(h)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "hasPathSum",
            "params": [
                {"name": "root", "type": "tree", "desc": "二叉树根节点"},
                {"name": "targetSum", "type": "int", "desc": "目标路径和"},
            ],
            "returns": "bool",
            "returnsDesc": "是否存在合法路径",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "22\n5 4 8 11 null 13 4 7 2 null null null 1\n", "output": "true\n"},
            {"input": "5\n1 2 3\n", "output": "false\n"},
            {"input": "0\nEMPTY\n", "output": "false\n"},
            {"input": "1\n1 2\n", "output": "false\n"},
            {"input": "-5\n-2 null -3\n", "output": "true\n"},
        ],
        "coreTests": [
            {"args": ["tree:[5,4,8,11,null,13,4,7,2,null,null,null,1]", 22], "expected": True},
            {"args": ["tree:[1,2,3]", 5], "expected": False},
            {"args": ["tree:[]", 0], "expected": False},
            {"args": ["tree:[1,2]", 1], "expected": False},
            {"args": ["tree:[-2,null,-3]", -5], "expected": True},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def hasPathSum(self, root, targetSum):
        if not root:
            return False
        if not root.left and not root.right:
            return root.val == targetSum
        rem = targetSum - root.val
        return self.hasPathSum(root.left, rem) or self.hasPathSum(root.right, rem)
""",
                "acm": """import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

def main():
    tok = sys.stdin.read().split()
    if not tok:
        return
    target = int(tok[0])
    nodes = tok[1:]
    if not nodes or nodes[0] in ('EMPTY', 'null'):
        print('false'); return
    root = TreeNode(int(nodes[0]))
    q = deque([root]); i = 1
    while q and i < len(nodes):
        cur = q.popleft()
        if i < len(nodes) and nodes[i] != 'null':
            cur.left = TreeNode(int(nodes[i])); q.append(cur.left)
        i += 1
        if i < len(nodes) and nodes[i] != 'null':
            cur.right = TreeNode(int(nodes[i])); q.append(cur.right)
        i += 1
    def dfs(node, rem):
        if not node: return False
        if not node.left and not node.right: return node.val == rem
        return dfs(node.left, rem - node.val) or dfs(node.right, rem - node.val)
    print('true' if dfs(root, target) else 'false')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    bool hasPathSum(TreeNode* root, int targetSum) {
        if (!root) return false;
        if (!root->left && !root->right) return root->val == targetSum;
        return hasPathSum(root->left, targetSum - root->val) || hasPathSum(root->right, targetSum - root->val);
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

struct Node { int val; Node *left = nullptr, *right = nullptr; Node(int v): val(v) {} };
bool dfs(Node* root, int target) {
    if (!root) return false;
    if (!root->left && !root->right) return root->val == target;
    return dfs(root->left, target - root->val) || dfs(root->right, target - root->val);
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int target;
    if (!(cin >> target)) return 0;
    vector<string> tok; string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "EMPTY" || tok[0] == "null") { cout << "false\\n"; return 0; }
    Node* root = new Node(stoi(tok[0]));
    queue<Node*> q; q.push(root);
    size_t i = 1;
    while (!q.empty() && i < tok.size()) {
        Node* cur = q.front(); q.pop();
        if (i < tok.size() && tok[i] != "null") { cur->left = new Node(stoi(tok[i])); q.push(cur->left); }
        i++;
        if (i < tok.size() && tok[i] != "null") { cur->right = new Node(stoi(tok[i])); q.push(cur->right); }
        i++;
    }
    cout << (dfs(root, target) ? "true" : "false") << '\\n';
    return 0;
}
""",
            },
            "c": """bool hasPathSum(struct TreeNode* root, int targetSum) {
    if (!root) return false;
    if (!root->left && !root->right) return root->val == targetSum;
    return hasPathSum(root->left, targetSum - root->val) || hasPathSum(root->right, targetSum - root->val);
}
""",
        },
    },
    {
        "id": 718,
        "slug": "maximum-length-of-repeated-subarray",
        "title": "最长重复子数组",
        "difficulty": "MEDIUM",
        "category": "多维动态规划",
        "vsCategory": "多维动态规划 (Multi-dimensional DP)",
        "topic": "动态规划",
        "desc": "给两个整数数组 nums1 和 nums2，返回两个数组中公共的、长度最长的连续子数组的长度。",
        "acmInput": "第一行两个整数 m 和 n。\n第二行 m 个整数表示 nums1。\n第三行 n 个整数表示 nums2。",
        "acmOutput": "输出最长公共子数组的长度。",
        "judge": "tokens",
        "explain": "二维 DP：dp[i][j] 表示以 nums1[i-1] 和 nums2[j-1] 结尾的最长公共连续子数组长度；相等时为 dp[i-1][j-1] + 1，否则为 0。\n时间 O(m * n)，空间 O(n)。",
        "constraints": "1 <= m, n <= 1000；0 <= nums1[i], nums2[i] <= 100",
        "idea": [
            "因为要求连续，dp[i][j] 定义为以 nums1[i-1] 和 nums2[j-1] 结尾的最长公共子数组长度。",
            "可用一维数组倒序滚动更新，空间降至 O(n)。",
        ],
        "complexity": "时间 O(m * n)，空间 O(n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "findLength",
            "params": [
                {"name": "nums1", "type": "int[]", "desc": "数组 1"},
                {"name": "nums2", "type": "int[]", "desc": "数组 2"},
            ],
            "returns": "int",
            "returnsDesc": "最长公共子数组长度",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "5 5\n1 2 3 2 1\n3 2 1 4 7\n", "output": "3\n"},
            {"input": "5 5\n0 0 0 0 0\n0 0 0 0 0\n", "output": "5\n"},
            {"input": "3 3\n1 2 3\n4 5 6\n", "output": "0\n"},
            {"input": "1 1\n7\n7\n", "output": "1\n"},
            {"input": "4 6\n1 0 1 0\n0 1 0 1 0 0\n", "output": "4\n"},
        ],
        "coreTests": [
            {"args": [[1, 2, 3, 2, 1], [3, 2, 1, 4, 7]], "expected": 3},
            {"args": [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0]], "expected": 5},
            {"args": [[1, 2, 3], [4, 5, 6]], "expected": 0},
            {"args": [[7], [7]], "expected": 1},
            {"args": [[1, 0, 1, 0], [0, 1, 0, 1, 0, 0]], "expected": 4},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def findLength(self, nums1, nums2):
        n = len(nums2)
        dp = [0] * (n + 1)
        best = 0
        for a in nums1:
            for j in range(n, 0, -1):
                if a == nums2[j - 1]:
                    dp[j] = dp[j - 1] + 1
                    if dp[j] > best:
                        best = dp[j]
                else:
                    dp[j] = 0
        return best
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    m, n = int(data[0]), int(data[1])
    nums1 = [int(x) for x in data[2:2 + m]]
    nums2 = [int(x) for x in data[2 + m:2 + m + n]]
    dp = [0] * (n + 1)
    best = 0
    for a in nums1:
        for j in range(n, 0, -1):
            if a == nums2[j - 1]:
                dp[j] = dp[j - 1] + 1
                if dp[j] > best:
                    best = dp[j]
            else:
                dp[j] = 0
    print(best)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int findLength(vector<int>& nums1, vector<int>& nums2) {
        int n = (int)nums2.size(), best = 0;
        vector<int> dp(n + 1, 0);
        for (int a : nums1) {
            for (int j = n; j >= 1; j--) {
                if (a == nums2[j - 1]) {
                    dp[j] = dp[j - 1] + 1;
                    best = max(best, dp[j]);
                } else {
                    dp[j] = 0;
                }
            }
        }
        return best;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m, n;
    if (!(cin >> m >> n)) return 0;
    vector<int> a(m), b(n);
    for (int i = 0; i < m; i++) cin >> a[i];
    for (int i = 0; i < n; i++) cin >> b[i];
    vector<int> dp(n + 1, 0);
    int best = 0;
    for (int x : a) {
        for (int j = n; j >= 1; j--) {
            if (x == b[j - 1]) { dp[j] = dp[j - 1] + 1; best = max(best, dp[j]); }
            else dp[j] = 0;
        }
    }
    cout << best << '\\n';
    return 0;
}
""",
            },
            "c": """int findLength(int* nums1, int nums1Size, int* nums2, int nums2Size) {
    int* dp = (int*)calloc((size_t)(nums2Size + 1), sizeof(int));
    int best = 0;
    for (int i = 0; i < nums1Size; i++) {
        for (int j = nums2Size; j >= 1; j--) {
            if (nums1[i] == nums2[j - 1]) {
                dp[j] = dp[j - 1] + 1;
                if (dp[j] > best) best = dp[j];
            } else {
                dp[j] = 0;
            }
        }
    }
    free(dp);
    return best;
}
""",
        },
    },
    {
        "id": 227,
        "slug": "basic-calculator-ii",
        "title": "基本计算器 II",
        "difficulty": "MEDIUM",
        "category": "栈",
        "vsCategory": "栈 (Stack)",
        "topic": "栈/字符串",
        "desc": "给你一个字符串表达式 s（含非负整数、+、-、*、/ 和空格），请你实现一个基本计算器来计算并返回它的值。整数除法向零截断。",
        "acmInput": "一行字符串表达式 s。",
        "acmOutput": "输出一个整数，表示表达式的计算结果。",
        "judge": "tokens",
        "explain": "单栈处理优先级：记录上一个运算符 preSign，遇到新运算符或末尾时，+ 入 +num、- 入 -num、* 与 / 立即与栈顶合并（注意 C/Python 负数向零截断差异）。\n时间 O(n)，空间 O(n)。",
        "constraints": "1 <= s.length <= 3 * 10^5；表达式总是有效的",
        "idea": [
            "遍历表达式并累计当前数字 num，维护上一个运算符 preSign（初值为 '+'）。",
            "遇到运算符或末尾时根据 preSign 处理：'+' 压 num，'-' 压 -num，'*' 栈顶乘 num，'/' 栈顶向零整除 num。",
            "最后栈内元素之和即为表达式结果。",
        ],
        "complexity": "时间 O(n)，空间 O(n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "calculate",
            "params": [{"name": "s", "type": "string", "desc": "四则运算表达式"}],
            "returns": "int",
            "returnsDesc": "表达式结果",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "3+2*2\n", "output": "7\n"},
            {"input": " 3/2 \n", "output": "1\n"},
            {"input": " 3+5 / 2 \n", "output": "5\n"},
            {"input": "14-3/2\n", "output": "13\n"},
            {"input": "1*2-3/4+5*6-7*8+9/10\n", "output": "-24\n"},
        ],
        "coreTests": [
            {"args": ["3+2*2"], "expected": 7},
            {"args": [" 3/2 "], "expected": 1},
            {"args": [" 3+5 / 2 "], "expected": 5},
            {"args": ["14-3/2"], "expected": 13},
            {"args": ["1*2-3/4+5*6-7*8+9/10"], "expected": -24},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def calculate(self, s):
        st, num, sign = [], 0, '+'
        n = len(s)
        for i, ch in enumerate(s):
            if '0' <= ch <= '9':
                num = num * 10 + ord(ch) - 48
            if ch in '+-*/' or i == n - 1:
                if sign == '+':
                    st.append(num)
                elif sign == '-':
                    st.append(-num)
                elif sign == '*':
                    st.append(st.pop() * num)
                elif sign == '/':
                    st.append(int(st.pop() / num))
                sign = ch
                num = 0
        return sum(st)
""",
                "acm": """import sys

def main():
    s = sys.stdin.readline().rstrip('\\r\\n')
    if not s:
        return
    st, num, sign = [], 0, '+'
    n = len(s)
    for i, ch in enumerate(s):
        if '0' <= ch <= '9':
            num = num * 10 + ord(ch) - 48
        if ch in '+-*/' or i == n - 1:
            if sign == '+': st.append(num)
            elif sign == '-': st.append(-num)
            elif sign == '*': st.append(st.pop() * num)
            elif sign == '/': st.append(int(st.pop() / num))
            sign = ch
            num = 0
    print(sum(st))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int calculate(string s) {
        vector<long long> st;
        long long num = 0;
        char sign = '+';
        int n = (int)s.size();
        for (int i = 0; i < n; i++) {
            char ch = s[i];
            if (isdigit((unsigned char)ch)) num = num * 10 + (ch - '0');
            if ((ch == '+' || ch == '-' || ch == '*' || ch == '/') || i == n - 1) {
                if (sign == '+') st.push_back(num);
                else if (sign == '-') st.push_back(-num);
                else if (sign == '*') st.back() *= num;
                else if (sign == '/') st.back() /= num;
                sign = ch;
                num = 0;
            }
        }
        long long ans = 0;
        for (long long v : st) ans += v;
        return (int)ans;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    getline(cin, s);
    vector<long long> st;
    long long num = 0;
    char sign = '+';
    int n = (int)s.size();
    for (int i = 0; i < n; i++) {
        char ch = s[i];
        if (isdigit((unsigned char)ch)) num = num * 10 + (ch - '0');
        if ((ch == '+' || ch == '-' || ch == '*' || ch == '/') || i == n - 1) {
            if (sign == '+') st.push_back(num);
            else if (sign == '-') st.push_back(-num);
            else if (sign == '*') st.back() *= num;
            else if (sign == '/') st.back() /= num;
            sign = ch;
            num = 0;
        }
    }
    long long ans = 0;
    for (long long v : st) ans += v;
    cout << ans << '\\n';
    return 0;
}
""",
            },
            "c": """int calculate(char* s) {
    int n = (int)strlen(s);
    long long* st = (long long*)malloc((size_t)(n + 1) * sizeof(long long));
    int top = 0;
    long long num = 0;
    char sign = '+';
    for (int i = 0; i < n; i++) {
        char ch = s[i];
        if (ch >= '0' && ch <= '9') num = num * 10 + (ch - '0');
        if (ch == '+' || ch == '-' || ch == '*' || ch == '/' || i == n - 1) {
            if (sign == '+') st[top++] = num;
            else if (sign == '-') st[top++] = -num;
            else if (sign == '*') st[top - 1] *= num;
            else if (sign == '/') st[top - 1] /= num;
            sign = ch;
            num = 0;
        }
    }
    long long ans = 0;
    for (int i = 0; i < top; i++) ans += st[i];
    free(st);
    return (int)ans;
}
""",
        },
    },
    {
        "id": 83,
        "slug": "remove-duplicates-from-sorted-list",
        "title": "删除排序链表中的重复元素",
        "difficulty": "EASY",
        "category": "链表",
        "vsCategory": "链表 (Linked List)",
        "topic": "链表",
        "desc": "给定一个已排序的链表的头 head，删除所有重复的元素，使每个元素只出现一次。返回已排序的链表。",
        "acmInput": "第一行一个整数 n。\n第二行 n 个空格分隔的升序整数（n 为 0 时可为空行）。",
        "acmOutput": "输出去重后的链表节点值，空格分隔；空链表输出 EMPTY。",
        "judge": "tokens",
        "explain": "单指针顺序遍历：若 cur.val == cur.next.val 则跳过 cur.next，否则 cur 前移。\n时间 O(n)，空间 O(1)。",
        "constraints": "0 <= n <= 300；-100 <= Node.val <= 100；链表按升序排列",
        "idea": [
            "因为链表有序，重复节点必然相邻。",
            "当 cur 与 cur.next 都存在时，若值相等则令 cur.next = cur.next.next，否则 cur = cur.next。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "deleteDuplicates",
            "params": [{"name": "head", "type": "list", "desc": "升序链表头节点"}],
            "returns": "list",
            "returnsDesc": "去重后的链表头节点",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "3\n1 1 2\n", "output": "1 2\n"},
            {"input": "5\n1 1 2 3 3\n", "output": "1 2 3\n"},
            {"input": "0\n\n", "output": "EMPTY\n"},
            {"input": "4\n1 1 1 1\n", "output": "1\n"},
            {"input": "3\n-2 -1 -1\n", "output": "-2 -1\n"},
        ],
        "coreTests": [
            {"args": ["list:[1,1,2]"], "expected": "list:[1,2]"},
            {"args": ["list:[1,1,2,3,3]"], "expected": "list:[1,2,3]"},
            {"args": ["list:[]"], "expected": "list:[]"},
            {"args": ["list:[1,1,1,1]"], "expected": "list:[1]"},
            {"args": ["list:[-2,-1,-1]"], "expected": "list:[-2,-1]"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def deleteDuplicates(self, head):
        cur = head
        while cur and cur.next:
            if cur.val == cur.next.val:
                cur.next = cur.next.next
            else:
                cur = cur.next
        return head
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    nums = [int(x) for x in data[1:1 + n]]
    out = []
    for x in nums:
        if not out or out[-1] != str(x):
            out.append(str(x))
    print(' '.join(out) if out else 'EMPTY')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    ListNode* deleteDuplicates(ListNode* head) {
        ListNode* cur = head;
        while (cur && cur->next) {
            if (cur->val == cur->next->val) cur->next = cur->next->next;
            else cur = cur->next;
        }
        return head;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> out;
    for (int i = 0; i < n; i++) {
        int x; cin >> x;
        if (out.empty() || out.back() != x) out.push_back(x);
    }
    if (out.empty()) cout << "EMPTY\\n";
    else {
        for (size_t i = 0; i < out.size(); i++) {
            if (i) cout << ' ';
            cout << out[i];
        }
        cout << '\\n';
    }
    return 0;
}
""",
            },
            "c": """struct ListNode* deleteDuplicates(struct ListNode* head) {
    struct ListNode* cur = head;
    while (cur && cur->next) {
        if (cur->val == cur->next->val) cur->next = cur->next->next;
        else cur = cur->next;
    }
    return head;
}
""",
        },
    },
]
