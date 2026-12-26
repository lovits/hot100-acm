"""CodeTop 100 extra problems (Part 1: 17 problems)."""

SPECS_PART1 = [
    {
        "id": 912,
        "displayId": "912",
        "slug": "sort-an-array",
        "title": "排序数组",
        "codetopAlias": "补充题4 · 手撕快速排序",
        "aliases": ["补充题4", "手撕快速排序", "912"],
        "difficulty": "MEDIUM",
        "category": "普通数组",
        "vsCategory": "数组 (Array)",
        "topic": "数组/排序",
        "desc": "给你一个整数数组 nums，请你将该数组升序排列。要求使用时间复杂度 O(n log n) 且尽可能节省额外空间的排序算法（面试中常考手撕快速排序或归并排序）。",
        "acmInput": "第一行一个整数 n，表示数组长度。\n第二行 n 个空格分隔的整数，表示 nums。",
        "acmOutput": "输出一行 n 个空格分隔的整数，表示升序排列后的数组。",
        "judge": "tokens",
        "explain": "随机化三路快速排序：随机选择基准值 pivot，将数组划分为小于、等于、大于 pivot 三部分，平均时间 O(n log n)，能有效避免有序或大量重复元素导致的退化。\n也可以用堆排序或归并排序保证最坏 O(n log n)。",
        "constraints": "1 <= nums.length <= 5 * 10^4；-5 * 10^4 <= nums[i] <= 5 * 10^4",
        "idea": [
            "随机选取基准值 pivot，把区间分成 < pivot、== pivot、> pivot 三段。",
            "只对 < pivot 和 > pivot 两段递归排序，避免大量重复值退化为 O(n^2)。",
            "也可使用归并排序或堆排序实现最坏 O(n log n)。",
        ],
        "complexity": "平均时间 O(n log n)，递归栈空间 O(log n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "sortArray",
            "params": [{"name": "nums", "type": "int[]", "desc": "整数数组"}],
            "returns": "int[]",
            "returnsDesc": "升序排列后的数组",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "4\n5 2 3 1\n", "output": "1 2 3 5\n"},
            {"input": "6\n5 1 1 2 0 0\n", "output": "0 0 1 1 2 5\n"},
            {"input": "1\n42\n", "output": "42\n"},
            {"input": "5\n-4 0 7 -9 4\n", "output": "-9 -4 0 4 7\n"},
            {"input": "5\n2 2 2 2 2\n", "output": "2 2 2 2 2\n"},
        ],
        "coreTests": [
            {"args": [[5, 2, 3, 1]], "expected": [1, 2, 3, 5]},
            {"args": [[5, 1, 1, 2, 0, 0]], "expected": [0, 0, 1, 1, 2, 5]},
            {"args": [[42]], "expected": [42]},
            {"args": [[-4, 0, 7, -9, 4]], "expected": [-9, -4, 0, 4, 7]},
            {"args": [[2, 2, 2, 2, 2]], "expected": [2, 2, 2, 2, 2]},
        ],
        "solutions": {
            "python3": {
                "core": """import random

class Solution:
    def sortArray(self, nums):
        def qsort(l, r):
            if l >= r:
                return
            pivot = nums[random.randint(l, r)]
            lt, i, gt = l, l, r
            while i <= gt:
                if nums[i] < pivot:
                    nums[lt], nums[i] = nums[i], nums[lt]
                    lt += 1
                    i += 1
                elif nums[i] > pivot:
                    nums[i], nums[gt] = nums[gt], nums[i]
                    gt -= 1
                else:
                    i += 1
            qsort(l, lt - 1)
            qsort(gt + 1, r)
        qsort(0, len(nums) - 1)
        return nums
""",
                "acm": """import sys
import random

def sort_array(nums):
    def qsort(l, r):
        if l >= r:
            return
        pivot = nums[random.randint(l, r)]
        lt, i, gt = l, l, r
        while i <= gt:
            if nums[i] < pivot:
                nums[lt], nums[i] = nums[i], nums[lt]
                lt += 1
                i += 1
            elif nums[i] > pivot:
                nums[i], nums[gt] = nums[gt], nums[i]
                gt -= 1
            else:
                i += 1
        qsort(l, lt - 1)
        qsort(gt + 1, r)
    qsort(0, len(nums) - 1)
    return nums

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    nums = [int(x) for x in data[1:1 + n]]
    print(' '.join(map(str, sort_array(nums))))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
    void qsort(vector<int>& a, int l, int r, uint32_t& seed) {
        if (l >= r) return;
        seed = seed * 1664525u + 1013904223u;
        int pivot = a[l + (int)(seed % (uint32_t)(r - l + 1))];
        int lt = l, i = l, gt = r;
        while (i <= gt) {
            if (a[i] < pivot) swap(a[lt++], a[i++]);
            else if (a[i] > pivot) swap(a[i], a[gt--]);
            else i++;
        }
        qsort(a, l, lt - 1, seed);
        qsort(a, gt + 1, r, seed);
    }
public:
    vector<int> sortArray(vector<int>& nums) {
        uint32_t seed = 20261226u;
        qsort(nums, 0, (int)nums.size() - 1, seed);
        return nums;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

void qsort3(vector<int>& a, int l, int r, uint32_t& seed) {
    if (l >= r) return;
    seed = seed * 1664525u + 1013904223u;
    int pivot = a[l + (int)(seed % (uint32_t)(r - l + 1))];
    int lt = l, i = l, gt = r;
    while (i <= gt) {
        if (a[i] < pivot) swap(a[lt++], a[i++]);
        else if (a[i] > pivot) swap(a[i], a[gt--]);
        else i++;
    }
    qsort3(a, l, lt - 1, seed);
    qsort3(a, gt + 1, r, seed);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    uint32_t seed = 20261226u;
    qsort3(a, 0, n - 1, seed);
    for (int i = 0; i < n; i++) {
        if (i) cout << ' ';
        cout << a[i];
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """static void qsort3_c(int* a, int l, int r, unsigned int* seed) {
    if (l >= r) return;
    *seed = (*seed) * 1664525u + 1013904223u;
    int pivot = a[l + (int)((*seed) % (unsigned int)(r - l + 1))];
    int lt = l, i = l, gt = r;
    while (i <= gt) {
        if (a[i] < pivot) { int t = a[lt]; a[lt++] = a[i]; a[i++] = t; }
        else if (a[i] > pivot) { int t = a[i]; a[i] = a[gt]; a[gt--] = t; }
        else i++;
    }
    qsort3_c(a, l, lt - 1, seed);
    qsort3_c(a, gt + 1, r, seed);
}

int* sortArray(int* nums, int numsSize, int* returnSize) {
    unsigned int seed = 20261226u;
    int* res = (int*)malloc((size_t)(numsSize > 0 ? numsSize : 1) * sizeof(int));
    for (int i = 0; i < numsSize; i++) res[i] = nums[i];
    if (numsSize > 1) qsort3_c(res, 0, numsSize - 1, &seed);
    *returnSize = numsSize;
    return res;
}
""",
        },
    },
    {
        "id": 88,
        "slug": "merge-sorted-array",
        "title": "合并两个有序数组",
        "difficulty": "EASY",
        "category": "双指针",
        "vsCategory": "双指针 (Two Pointers)",
        "topic": "双指针/数组",
        "desc": "给你两个按非递减顺序排列的整数数组 nums1 和 nums2，以及整数 m 和 n。请你将 nums2 合并到 nums1 中，使合并后的数组同样按非递减顺序排列，结果原地存储在 nums1 中（长度为 m + n）。",
        "acmInput": "第一行两个整数 m 和 n。\n第二行 m 个整数表示 nums1 前 m 个有效元素（m 为 0 时可为空行）。\n第三行 n 个整数表示 nums2（n 为 0 时可为空行）。",
        "acmOutput": "输出一行 m + n 个空格分隔的整数，表示合并后的有序数组。",
        "judge": "tokens",
        "explain": "逆向双指针：从 nums1 末尾 m+n-1 开始填数，比较 nums1[i] 与 nums2[j]，将较大者放入末尾，避免覆盖尚未处理的元素。\n时间 O(m + n)，空间 O(1)。",
        "constraints": "0 <= m, n <= 200；1 <= m + n <= 200；nums1.length == m + n",
        "idea": [
            "若从前往后归并会覆盖 nums1 中尚未比较的元素。",
            "改用两个指针分别指向 nums1[m-1] 和 nums2[n-1]，从后往前把较大的元素填入 nums1[m+n-1]。",
            "若 nums2 仍有剩余，将其依次填入 nums1 前端即可。",
        ],
        "complexity": "时间 O(m + n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "merge",
            "params": [
                {"name": "nums1", "type": "int[]", "desc": "长度为 m+n 的目标有序数组"},
                {"name": "m", "type": "int", "desc": "nums1 有效元素个数"},
                {"name": "nums2", "type": "int[]", "desc": "有序数组 nums2"},
                {"name": "n", "type": "int", "desc": "nums2 元素个数"},
            ],
            "returns": "void",
            "returnsDesc": "原地修改 nums1",
            "mutates": 0,
        },
        "acmTests": [
            {"input": "3 3\n1 2 3\n2 5 6\n", "output": "1 2 2 3 5 6\n"},
            {"input": "1 0\n1\n\n", "output": "1\n"},
            {"input": "0 1\n\n1\n", "output": "1\n"},
            {"input": "3 2\n4 5 6\n1 2\n", "output": "1 2 4 5 6\n"},
            {"input": "2 3\n-3 0\n-2 -1 5\n", "output": "-3 -2 -1 0 5\n"},
        ],
        "coreTests": [
            {"args": [[1, 2, 3, 0, 0, 0], 3, [2, 5, 6], 3], "expected": [1, 2, 2, 3, 5, 6]},
            {"args": [[1], 1, [], 0], "expected": [1]},
            {"args": [[0], 0, [1], 1], "expected": [1]},
            {"args": [[4, 5, 6, 0, 0], 3, [1, 2], 2], "expected": [1, 2, 4, 5, 6]},
            {"args": [[-3, 0, 0, 0, 0], 2, [-2, -1, 5], 3], "expected": [-3, -2, -1, 0, 5]},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def merge(self, nums1, m, nums2, n):
        i, j, k = m - 1, n - 1, m + n - 1
        while j >= 0:
            if i >= 0 and nums1[i] > nums2[j]:
                nums1[k] = nums1[i]
                i -= 1
            else:
                nums1[k] = nums2[j]
                j -= 1
            k -= 1
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    m, n = int(data[0]), int(data[1])
    nums1 = [int(x) for x in data[2:2 + m]] + [0] * n
    nums2 = [int(x) for x in data[2 + m:2 + m + n]]
    i, j, k = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[k] = nums1[i]
            i -= 1
        else:
            nums1[k] = nums2[j]
            j -= 1
        k -= 1
    print(' '.join(map(str, nums1)))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    void merge(vector<int>& nums1, int m, vector<int>& nums2, int n) {
        int i = m - 1, j = n - 1, k = m + n - 1;
        while (j >= 0) {
            if (i >= 0 && nums1[i] > nums2[j]) nums1[k--] = nums1[i--];
            else nums1[k--] = nums2[j--];
        }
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
    vector<int> a(m + n, 0), b(n);
    for (int i = 0; i < m; i++) cin >> a[i];
    for (int i = 0; i < n; i++) cin >> b[i];
    int i = m - 1, j = n - 1, k = m + n - 1;
    while (j >= 0) {
        if (i >= 0 && a[i] > b[j]) a[k--] = a[i--];
        else a[k--] = b[j--];
    }
    for (int t = 0; t < m + n; t++) {
        if (t) cout << ' ';
        cout << a[t];
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """void merge(int* nums1, int nums1Size, int m, int* nums2, int nums2Size, int n) {
    (void)nums1Size; (void)nums2Size;
    int i = m - 1, j = n - 1, k = m + n - 1;
    while (j >= 0) {
        if (i >= 0 && nums1[i] > nums2[j]) nums1[k--] = nums1[i--];
        else nums1[k--] = nums2[j--];
    }
}
""",
        },
    },
    {
        "id": 92,
        "slug": "reverse-linked-list-ii",
        "title": "反转链表 II",
        "difficulty": "MEDIUM",
        "category": "链表",
        "vsCategory": "链表 (Linked List)",
        "topic": "链表",
        "desc": "给你单链表的头指针 head 和两个整数 left 和 right，其中 left <= right。请你反转从位置 left 到位置 right 的链表节点，返回反转后的链表。",
        "acmInput": "第一行三个整数 n、left、right。\n第二行 n 个空格分隔的整数，表示链表节点值。",
        "acmOutput": "输出一行 n 个空格分隔的整数，表示反转后的链表。",
        "judge": "tokens",
        "explain": "使用哑节点 dummy 统一处理 left=1 的情况，定位到 left 前驱 pre，然后进行 right-left 次头插法反转。\n时间 O(n)，空间 O(1)。",
        "constraints": "1 <= n <= 500；-500 <= Node.val <= 500；1 <= left <= right <= n",
        "idea": [
            "创建哑节点 dummy 指向 head，先让 pre 走 left-1 步到达反转区间前驱。",
            "固定 cur = pre.next，循环 right-left 次，每次将 cur.next 摘下并头插到 pre 之后。",
            "返回 dummy.next，一次遍历完成原地反转。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "reverseBetween",
            "params": [
                {"name": "head", "type": "list", "desc": "链表头节点"},
                {"name": "left", "type": "int", "desc": "反转起始位置（从 1 开始）"},
                {"name": "right", "type": "int", "desc": "反转结束位置（从 1 开始）"},
            ],
            "returns": "list",
            "returnsDesc": "反转后的链表头节点",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "5 2 4\n1 2 3 4 5\n", "output": "1 4 3 2 5\n"},
            {"input": "1 1 1\n5\n", "output": "5\n"},
            {"input": "5 1 5\n1 2 3 4 5\n", "output": "5 4 3 2 1\n"},
            {"input": "4 1 2\n10 20 30 40\n", "output": "20 10 30 40\n"},
            {"input": "4 3 4\n10 20 30 40\n", "output": "10 20 40 30\n"},
        ],
        "coreTests": [
            {"args": ["list:[1,2,3,4,5]", 2, 4], "expected": "list:[1,4,3,2,5]"},
            {"args": ["list:[5]", 1, 1], "expected": "list:[5]"},
            {"args": ["list:[1,2,3,4,5]", 1, 5], "expected": "list:[5,4,3,2,1]"},
            {"args": ["list:[10,20,30,40]", 1, 2], "expected": "list:[20,10,30,40]"},
            {"args": ["list:[10,20,30,40]", 3, 4], "expected": "list:[10,20,40,30]"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def reverseBetween(self, head, left, right):
        dummy = ListNode(0, head)
        pre = dummy
        for _ in range(left - 1):
            pre = pre.next
        cur = pre.next
        for _ in range(right - left):
            nxt = cur.next
            cur.next = nxt.next
            nxt.next = pre.next
            pre.next = nxt
        return dummy.next
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n, left, right = int(data[0]), int(data[1]), int(data[2])
    nums = [int(x) for x in data[3:3 + n]]
    nums[left - 1:right] = nums[left - 1:right][::-1]
    print(' '.join(map(str, nums)))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    ListNode* reverseBetween(ListNode* head, int left, int right) {
        ListNode dummy(0);
        dummy.next = head;
        ListNode* pre = &dummy;
        for (int i = 0; i < left - 1; i++) pre = pre->next;
        ListNode* cur = pre->next;
        for (int i = 0; i < right - left; i++) {
            ListNode* nxt = cur->next;
            cur->next = nxt->next;
            nxt->next = pre->next;
            pre->next = nxt;
        }
        return dummy.next;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, left, right;
    if (!(cin >> n >> left >> right)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    reverse(a.begin() + left - 1, a.begin() + right);
    for (int i = 0; i < n; i++) {
        if (i) cout << ' ';
        cout << a[i];
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """struct ListNode* reverseBetween(struct ListNode* head, int left, int right) {
    struct ListNode dummy = {0, head};
    struct ListNode* pre = &dummy;
    for (int i = 0; i < left - 1; i++) pre = pre->next;
    struct ListNode* cur = pre->next;
    for (int i = 0; i < right - left; i++) {
        struct ListNode* nxt = cur->next;
        cur->next = nxt->next;
        nxt->next = pre->next;
        pre->next = nxt;
    }
    return dummy.next;
}
""",
        },
    },
    {
        "id": 103,
        "slug": "binary-tree-zigzag-level-order-traversal",
        "title": "二叉树的锯齿形层序遍历",
        "difficulty": "MEDIUM",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/BFS",
        "desc": "给你二叉树的根节点 root，返回其节点值的锯齿形层序遍历（即先从左往右，再从右往左进行下一层遍历，以此类推，层与层之间交替进行）。",
        "acmInput": "第一行输入二叉树的层序序列，空格分隔，空节点用 null 表示；空树输入 EMPTY。",
        "acmOutput": "每行输出一层的节点值，空格分隔；空树输出 EMPTY。",
        "judge": "tokens",
        "explain": "BFS 层序遍历，偶数层（0 起）从左到右写入，奇数层反转或倒序写入结果数组。\n时间 O(n)，空间 O(n)。",
        "constraints": "树中节点数目在范围 [0, 2000] 内；-100 <= Node.val <= 100",
        "idea": [
            "用队列进行标准 BFS，每次固定取出当前层 size 个节点。",
            "维护布尔标志 left_to_right，奇数层将当前层数组反转后再加入答案。",
            "空树直接返回空数组（ACM 输出 EMPTY）。",
        ],
        "complexity": "时间 O(n)，空间 O(n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "zigzagLevelOrder",
            "params": [{"name": "root", "type": "tree", "desc": "二叉树根节点"}],
            "returns": "int[][]",
            "returnsDesc": "锯齿形层序遍历结果",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "3 9 20 null null 15 7\n", "output": "3\n20 9\n15 7\n"},
            {"input": "1\n", "output": "1\n"},
            {"input": "EMPTY\n", "output": "EMPTY\n"},
            {"input": "1 2 3 4 null null 5\n", "output": "1\n3 2\n4 5\n"},
            {"input": "1 2 3 4 5 6 7\n", "output": "1\n3 2\n4 5 6 7\n"},
        ],
        "coreTests": [
            {"args": ["tree:[3,9,20,null,null,15,7]"], "expected": [[3], [20, 9], [15, 7]]},
            {"args": ["tree:[1]"], "expected": [[1]]},
            {"args": ["tree:[]"], "expected": []},
            {"args": ["tree:[1,2,3,4,null,null,5]"], "expected": [[1], [3, 2], [4, 5]]},
            {"args": ["tree:[1,2,3,4,5,6,7]"], "expected": [[1], [3, 2], [4, 5, 6, 7]]},
        ],
        "solutions": {
            "python3": {
                "core": """from collections import deque

class Solution:
    def zigzagLevelOrder(self, root):
        if not root:
            return []
        res, q, rev = [], deque([root]), False
        while q:
            level = []
            for _ in range(len(q)):
                node = q.popleft()
                level.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            if rev:
                level.reverse()
            res.append(level)
            rev = not rev
        return res
""",
                "acm": """import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

def build(tokens):
    if not tokens or tokens[0] in ('EMPTY', 'null'):
        return None
    root = TreeNode(int(tokens[0]))
    q = deque([root])
    i = 1
    while q and i < len(tokens):
        node = q.popleft()
        if i < len(tokens) and tokens[i] != 'null':
            node.left = TreeNode(int(tokens[i]))
            q.append(node.left)
        i += 1
        if i < len(tokens) and tokens[i] != 'null':
            node.right = TreeNode(int(tokens[i]))
            q.append(node.right)
        i += 1
    return root

def main():
    tokens = sys.stdin.read().split()
    root = build(tokens)
    if not root:
        print('EMPTY')
        return
    q, rev = deque([root]), False
    out = []
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        if rev:
            level.reverse()
        out.append(' '.join(map(str, level)))
        rev = not rev
    print('\\n'.join(out))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    vector<vector<int>> zigzagLevelOrder(TreeNode* root) {
        if (!root) return {};
        vector<vector<int>> res;
        queue<TreeNode*> q;
        q.push(root);
        bool rev = false;
        while (!q.empty()) {
            int sz = (int)q.size();
            vector<int> level;
            for (int i = 0; i < sz; i++) {
                TreeNode* node = q.front(); q.pop();
                level.push_back(node->val);
                if (node->left) q.push(node->left);
                if (node->right) q.push(node->right);
            }
            if (rev) reverse(level.begin(), level.end());
            res.push_back(move(level));
            rev = !rev;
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
    vector<string> tok;
    string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "EMPTY" || tok[0] == "null") {
        cout << "EMPTY\\n";
        return 0;
    }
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
    queue<Node*> bfs; bfs.push(root);
    bool rev = false;
    while (!bfs.empty()) {
        int sz = (int)bfs.size();
        vector<int> level;
        for (int k = 0; k < sz; k++) {
            Node* cur = bfs.front(); bfs.pop();
            level.push_back(cur->val);
            if (cur->left) bfs.push(cur->left);
            if (cur->right) bfs.push(cur->right);
        }
        if (rev) reverse(level.begin(), level.end());
        for (size_t k = 0; k < level.size(); k++) {
            if (k) cout << ' ';
            cout << level[k];
        }
        cout << '\\n';
        rev = !rev;
    }
    return 0;
}
""",
            },
            "c": """int** zigzagLevelOrder(struct TreeNode* root, int* returnSize, int** returnColumnSizes) {
    *returnSize = 0;
    if (!root) { *returnColumnSizes = NULL; return NULL; }
    int** res = (int**)malloc(2005 * sizeof(int*));
    int* cols = (int*)malloc(2005 * sizeof(int));
    struct TreeNode* q[2005];
    int head = 0, tail = 0, rev = 0;
    q[tail++] = root;
    while (head < tail) {
        int sz = tail - head;
        int* level = (int*)malloc((size_t)sz * sizeof(int));
        for (int i = 0; i < sz; i++) {
            struct TreeNode* node = q[head++];
            level[rev ? (sz - 1 - i) : i] = node->val;
            if (node->left) q[tail++] = node->left;
            if (node->right) q[tail++] = node->right;
        }
        cols[*returnSize] = sz;
        res[(*returnSize)++] = level;
        rev ^= 1;
    }
    *returnColumnSizes = cols;
    return res;
}
""",
        },
    },
    {
        "id": 143,
        "slug": "reorder-list",
        "title": "重排链表",
        "difficulty": "MEDIUM",
        "category": "链表",
        "vsCategory": "链表 (Linked List)",
        "topic": "链表/双指针",
        "desc": "给定一个单链表 L: L0 → L1 → … → Ln-1 → Ln，请将其原地重新排列为 L0 → Ln → L1 → Ln-1 → L2 → Ln-2 → …。",
        "acmInput": "第一行一个整数 n，表示链表长度。\n第二行 n 个空格分隔的整数，表示链表节点值。",
        "acmOutput": "输出一行 n 个空格分隔的整数，表示重排后的链表。",
        "judge": "tokens",
        "explain": "三步经典链表操作：① 快慢指针找中点；② 反转后半段链表；③ 交替合并前半段与反转后的后半段。\n时间 O(n)，空间 O(1)。",
        "constraints": "1 <= n <= 5 * 10^4；1 <= Node.val <= 1000",
        "idea": [
            "使用快慢指针定位链表中点，并将链表从此处断开。",
            "原地反转后半段链表。",
            "依次交叉合并前半段与后半段节点即可。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "reorderList",
            "params": [{"name": "head", "type": "list", "desc": "链表头节点"}],
            "returns": "void",
            "returnsDesc": "原地重排链表",
            "mutates": 0,
        },
        "acmTests": [
            {"input": "4\n1 2 3 4\n", "output": "1 4 2 3\n"},
            {"input": "5\n1 2 3 4 5\n", "output": "1 5 2 4 3\n"},
            {"input": "1\n1\n", "output": "1\n"},
            {"input": "2\n1 2\n", "output": "1 2\n"},
            {"input": "6\n1 2 3 4 5 6\n", "output": "1 6 2 5 3 4\n"},
        ],
        "coreTests": [
            {"args": ["list:[1,2,3,4]"], "expected": "list:[1,4,2,3]"},
            {"args": ["list:[1,2,3,4,5]"], "expected": "list:[1,5,2,4,3]"},
            {"args": ["list:[1]"], "expected": "list:[1]"},
            {"args": ["list:[1,2]"], "expected": "list:[1,2]"},
            {"args": ["list:[1,2,3,4,5,6]"], "expected": "list:[1,6,2,5,3,4]"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def reorderList(self, head):
        if not head or not head.next:
            return
        slow, fast = head, head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next
        cur = slow.next
        slow.next = None
        prev = None
        while cur:
            nxt = cur.next
            cur.next = prev
            prev = cur
            cur = nxt
        p1, p2 = head, prev
        while p2:
            n1, n2 = p1.next, p2.next
            p1.next = p2
            p2.next = n1
            p1, p2 = n1, n2
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    nums = [int(x) for x in data[1:1 + n]]
    l, r = 0, n - 1
    out = []
    while l <= r:
        out.append(str(nums[l]))
        if l != r:
            out.append(str(nums[r]))
        l += 1
        r -= 1
    print(' '.join(out))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    void reorderList(ListNode* head) {
        if (!head || !head->next) return;
        ListNode *slow = head, *fast = head;
        while (fast->next && fast->next->next) {
            slow = slow->next;
            fast = fast->next->next;
        }
        ListNode *cur = slow->next, *prev = nullptr;
        slow->next = nullptr;
        while (cur) {
            ListNode* nxt = cur->next;
            cur->next = prev;
            prev = cur;
            cur = nxt;
        }
        ListNode *p1 = head, *p2 = prev;
        while (p2) {
            ListNode *n1 = p1->next, *n2 = p2->next;
            p1->next = p2;
            p2->next = n1;
            p1 = n1;
            p2 = n2;
        }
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
    bool first = true;
    while (l <= r) {
        if (!first) cout << ' ';
        cout << a[l++];
        first = false;
        if (l <= r) cout << ' ' << a[r--];
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """void reorderList(struct ListNode* head) {
    if (!head || !head->next) return;
    struct ListNode *slow = head, *fast = head;
    while (fast->next && fast->next->next) {
        slow = slow->next;
        fast = fast->next->next;
    }
    struct ListNode *cur = slow->next, *prev = NULL;
    slow->next = NULL;
    while (cur) {
        struct ListNode* nxt = cur->next;
        cur->next = prev;
        prev = cur;
        cur = nxt;
    }
    struct ListNode *p1 = head, *p2 = prev;
    while (p2) {
        struct ListNode *n1 = p1->next, *n2 = p2->next;
        p1->next = p2;
        p2->next = n1;
        p1 = n1;
        p2 = n2;
    }
}
""",
        },
    },
    {
        "id": 415,
        "slug": "add-strings",
        "title": "字符串相加",
        "difficulty": "EASY",
        "category": "双指针",
        "vsCategory": "双指针 (Two Pointers)",
        "topic": "双指针/字符串",
        "desc": "给定两个字符串形式的非负整数 num1 和 num2，计算它们的和并同样以字符串形式返回。不能使用内置的大整数库或直接转成整数。",
        "acmInput": "第一行字符串 num1，第二行字符串 num2。",
        "acmOutput": "输出一行字符串，表示两数之和。",
        "judge": "tokens",
        "explain": "双指针模拟竖式加法：从两串末尾向前逐位相加并维护进位 carry，最后反转结果字符串。\n时间 O(max(m, n))，空间 O(max(m, n))。",
        "constraints": "1 <= num1.length, num2.length <= 10^4；只包含数字且无前导零（0 除外）",
        "idea": [
            "设指针 i、j 分别指向 num1 和 num2 的末位，进位 carry = 0。",
            "只要 i >= 0 或 j >= 0 或 carry > 0，就累加当前位并记录 s % 10、更新 carry = s // 10。",
            "最终把结果列表反转拼接即可。",
        ],
        "complexity": "时间 O(max(m, n))，空间 O(max(m, n))。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "addStrings",
            "params": [
                {"name": "num1", "type": "string", "desc": "非负整数字符串 1"},
                {"name": "num2", "type": "string", "desc": "非负整数字符串 2"},
            ],
            "returns": "string",
            "returnsDesc": "相加结果字符串",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "11\n123\n", "output": "134\n"},
            {"input": "456\n77\n", "output": "533\n"},
            {"input": "0\n0\n", "output": "0\n"},
            {"input": "999\n1\n", "output": "1000\n"},
            {"input": "98765432109876543210\n12345678901234567890\n", "output": "111111111011111111100\n"},
        ],
        "coreTests": [
            {"args": ["11", "123"], "expected": "134"},
            {"args": ["456", "77"], "expected": "533"},
            {"args": ["0", "0"], "expected": "0"},
            {"args": ["999", "1"], "expected": "1000"},
            {"args": ["98765432109876543210", "12345678901234567890"], "expected": "111111111011111111100"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def addStrings(self, num1, num2):
        i, j, carry = len(num1) - 1, len(num2) - 1, 0
        res = []
        while i >= 0 or j >= 0 or carry:
            s = carry
            if i >= 0:
                s += ord(num1[i]) - 48
                i -= 1
            if j >= 0:
                s += ord(num2[j]) - 48
                j -= 1
            res.append(str(s % 10))
            carry = s // 10
        return ''.join(reversed(res))
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if len(data) < 2:
        return
    num1, num2 = data[0], data[1]
    i, j, carry = len(num1) - 1, len(num2) - 1, 0
    res = []
    while i >= 0 or j >= 0 or carry:
        s = carry
        if i >= 0:
            s += ord(num1[i]) - 48
            i -= 1
        if j >= 0:
            s += ord(num2[j]) - 48
            j -= 1
        res.append(str(s % 10))
        carry = s // 10
    print(''.join(reversed(res)))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    string addStrings(string num1, string num2) {
        int i = (int)num1.size() - 1, j = (int)num2.size() - 1, carry = 0;
        string res;
        while (i >= 0 || j >= 0 || carry) {
            int s = carry;
            if (i >= 0) s += num1[i--] - '0';
            if (j >= 0) s += num2[j--] - '0';
            res.push_back((char)('0' + s % 10));
            carry = s / 10;
        }
        reverse(res.begin(), res.end());
        return res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string a, b;
    if (!(cin >> a >> b)) return 0;
    int i = (int)a.size() - 1, j = (int)b.size() - 1, carry = 0;
    string res;
    while (i >= 0 || j >= 0 || carry) {
        int s = carry;
        if (i >= 0) s += a[i--] - '0';
        if (j >= 0) s += b[j--] - '0';
        res.push_back((char)('0' + s % 10));
        carry = s / 10;
    }
    reverse(res.begin(), res.end());
    cout << res << '\\n';
    return 0;
}
""",
            },
            "c": """char* addStrings(char* num1, char* num2) {
    int i = (int)strlen(num1) - 1, j = (int)strlen(num2) - 1, carry = 0, len = 0;
    int cap = (i > j ? i : j) + 3;
    char* res = (char*)malloc((size_t)cap);
    while (i >= 0 || j >= 0 || carry) {
        int s = carry;
        if (i >= 0) s += num1[i--] - '0';
        if (j >= 0) s += num2[j--] - '0';
        res[len++] = (char)('0' + s % 10);
        carry = s / 10;
    }
    for (int l = 0, r = len - 1; l < r; l++, r--) {
        char t = res[l]; res[l] = res[r]; res[r] = t;
    }
    res[len] = '\\0';
    return res;
}
""",
        },
    },
    {
        "id": 82,
        "slug": "remove-duplicates-from-sorted-list-ii",
        "title": "删除排序链表中的重复元素 II",
        "difficulty": "MEDIUM",
        "category": "链表",
        "vsCategory": "链表 (Linked List)",
        "topic": "链表/双指针",
        "desc": "给定一个已排序的链表的头 head，删除原始链表中所有重复数字的节点，只留下不同的数字。返回同样已排序的链表。",
        "acmInput": "第一行一个整数 n，表示链表长度。\n第二行 n 个空格分隔的整数（n 为 0 时可为空行）。",
        "acmOutput": "输出一行保留的节点值，空格分隔；全部删光或空链表时输出 EMPTY。",
        "judge": "tokens",
        "explain": "哑节点 + 指针扫描：若 cur.next 与 cur.next.next 值相同，记录该重复值并跳过所有等于该值的节点；否则 cur 后移。\n时间 O(n)，空间 O(1)。",
        "constraints": "0 <= n <= 300；-100 <= Node.val <= 100；链表按升序排列",
        "idea": [
            "头节点也可能被删去，因此引入哑节点 dummy。",
            "检查 cur.next 与 cur.next.next 是否相等；若相等，记 x = cur.next.val，持续跳过所有值为 x 的节点。",
            "否则令 cur = cur.next。最后返回 dummy.next。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "deleteDuplicates",
            "params": [{"name": "head", "type": "list", "desc": "升序链表头节点"}],
            "returns": "list",
            "returnsDesc": "删除所有重复节点后的链表",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "7\n1 2 3 3 4 4 5\n", "output": "1 2 5\n"},
            {"input": "5\n1 1 1 2 3\n", "output": "2 3\n"},
            {"input": "4\n1 1 2 2\n", "output": "EMPTY\n"},
            {"input": "0\n\n", "output": "EMPTY\n"},
            {"input": "3\n1 2 2\n", "output": "1\n"},
        ],
        "coreTests": [
            {"args": ["list:[1,2,3,3,4,4,5]"], "expected": "list:[1,2,5]"},
            {"args": ["list:[1,1,1,2,3]"], "expected": "list:[2,3]"},
            {"args": ["list:[1,1,2,2]"], "expected": "list:[]"},
            {"args": ["list:[]"], "expected": "list:[]"},
            {"args": ["list:[1,2,2]"], "expected": "list:[1]"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def deleteDuplicates(self, head):
        dummy = ListNode(0, head)
        cur = dummy
        while cur.next and cur.next.next:
            if cur.next.val == cur.next.next.val:
                x = cur.next.val
                while cur.next and cur.next.val == x:
                    cur.next = cur.next.next
            else:
                cur = cur.next
        return dummy.next
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    nums = [int(x) for x in data[1:1 + n]]
    out = []
    i = 0
    while i < n:
        j = i + 1
        while j < n and nums[j] == nums[i]:
            j += 1
        if j == i + 1:
            out.append(str(nums[i]))
        i = j
    print(' '.join(out) if out else 'EMPTY')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    ListNode* deleteDuplicates(ListNode* head) {
        ListNode dummy(0);
        dummy.next = head;
        ListNode* cur = &dummy;
        while (cur->next && cur->next->next) {
            if (cur->next->val == cur->next->next->val) {
                int x = cur->next->val;
                while (cur->next && cur->next->val == x) cur->next = cur->next->next;
            } else {
                cur = cur->next;
            }
        }
        return dummy.next;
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
    vector<int> a(n), out;
    for (int i = 0; i < n; i++) cin >> a[i];
    for (int i = 0; i < n; ) {
        int j = i + 1;
        while (j < n && a[j] == a[i]) j++;
        if (j == i + 1) out.push_back(a[i]);
        i = j;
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
    struct ListNode dummy = {0, head};
    struct ListNode* cur = &dummy;
    while (cur->next && cur->next->next) {
        if (cur->next->val == cur->next->next->val) {
            int x = cur->next->val;
            while (cur->next && cur->next->val == x) cur->next = cur->next->next;
        } else {
            cur = cur->next;
        }
    }
    return dummy.next;
}
""",
        },
    },
    {
        "id": 93,
        "slug": "restore-ip-addresses",
        "title": "复原 IP 地址",
        "difficulty": "MEDIUM",
        "category": "回溯",
        "vsCategory": "回溯 (Backtracking)",
        "topic": "回溯/字符串",
        "desc": "有效 IP 地址由四个位于 0 到 255 之间、且不含前导零的整数用 '.' 分隔构成。给定只包含数字的字符串 s，返回所有可能从 s 获得的合法 IP 地址。",
        "acmInput": "一行数字字符串 s。",
        "acmOutput": "每行输出一个合法 IP 地址（顺序不限）；若无合法结果输出 EMPTY。",
        "judge": "unordered-tokens",
        "explain": "回溯枚举 4 段切分位置，每段长度 1~3，校验无前导零且数值 <= 255，并在剩余长度不可能合法时剪枝。\n最多 3^4 种尝试，时间 O(1)。",
        "constraints": "1 <= s.length <= 20；s 仅由数字组成",
        "idea": [
            "将 s 划分为 4 段，当前段起点为 idx，长度尝试 1、2、3。",
            "剪枝：若长度 > 1 且首字符为 '0'，或数值 > 255，跳过该分支。",
            "若第 4 段恰好用完所有字符，则拼接成 IP 加入答案。",
        ],
        "complexity": "时间 O(3^4) = O(1)，递归深度 O(4) = O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "restoreIpAddresses",
            "params": [{"name": "s", "type": "string", "desc": "数字字符串"}],
            "returns": "string[]",
            "returnsDesc": "所有合法 IP 地址",
            "mutates": -1,
            "comparison": "unordered",
        },
        "acmTests": [
            {"input": "25525511135\n", "output": "255.255.11.135\n255.255.111.35\n"},
            {"input": "0000\n", "output": "0.0.0.0\n"},
            {"input": "101023\n", "output": "1.0.10.23\n1.0.102.3\n10.1.0.23\n10.10.2.3\n101.0.2.3\n"},
            {"input": "1111111111111\n", "output": "EMPTY\n"},
            {"input": "010010\n", "output": "0.10.0.10\n0.100.1.0\n"},
        ],
        "coreTests": [
            {"args": ["25525511135"], "expected": ["255.255.11.135", "255.255.111.35"]},
            {"args": ["0000"], "expected": ["0.0.0.0"]},
            {"args": ["101023"], "expected": ["1.0.10.23", "1.0.102.3", "10.1.0.23", "10.10.2.3", "101.0.2.3"]},
            {"args": ["1111111111111"], "expected": []},
            {"args": ["010010"], "expected": ["0.10.0.10", "0.100.1.0"]},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def restoreIpAddresses(self, s):
        n = len(s)
        res, path = [], []
        def dfs(idx):
            if len(path) == 4:
                if idx == n:
                    res.append('.'.join(path))
                return
            remain = n - idx
            left_parts = 4 - len(path)
            if remain < left_parts or remain > left_parts * 3:
                return
            for ln in range(1, 4):
                if idx + ln > n:
                    break
                seg = s[idx:idx + ln]
                if (ln > 1 and seg[0] == '0') or int(seg) > 255:
                    break
                path.append(seg)
                dfs(idx + ln)
                path.pop()
        dfs(0)
        return res
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    s = data[0]
    n = len(s)
    res, path = [], []
    def dfs(idx):
        if len(path) == 4:
            if idx == n:
                res.append('.'.join(path))
            return
        remain = n - idx
        left_parts = 4 - len(path)
        if remain < left_parts or remain > left_parts * 3:
            return
        for ln in range(1, 4):
            if idx + ln > n:
                break
            seg = s[idx:idx + ln]
            if (ln > 1 and seg[0] == '0') or int(seg) > 255:
                break
            path.append(seg)
            dfs(idx + ln)
            path.pop()
    dfs(0)
    print('\\n'.join(res) if res else 'EMPTY')

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
    void dfs(const string& s, int idx, vector<string>& path, vector<string>& res) {
        int n = (int)s.size();
        if (path.size() == 4) {
            if (idx == n) res.push_back(path[0] + "." + path[1] + "." + path[2] + "." + path[3]);
            return;
        }
        int rem = n - idx, left = 4 - (int)path.size();
        if (rem < left || rem > left * 3) return;
        for (int ln = 1; ln <= 3 && idx + ln <= n; ln++) {
            if (ln > 1 && s[idx] == '0') break;
            string seg = s.substr(idx, ln);
            if (stoi(seg) > 255) break;
            path.push_back(seg);
            dfs(s, idx + ln, path, res);
            path.pop_back();
        }
    }
public:
    vector<string> restoreIpAddresses(string s) {
        vector<string> path, res;
        dfs(s, 0, path, res);
        return res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

void dfs(const string& s, int idx, vector<string>& path, vector<string>& res) {
    int n = (int)s.size();
    if (path.size() == 4) {
        if (idx == n) res.push_back(path[0] + "." + path[1] + "." + path[2] + "." + path[3]);
        return;
    }
    int rem = n - idx, left = 4 - (int)path.size();
    if (rem < left || rem > left * 3) return;
    for (int ln = 1; ln <= 3 && idx + ln <= n; ln++) {
        if (ln > 1 && s[idx] == '0') break;
        string seg = s.substr(idx, ln);
        if (stoi(seg) > 255) break;
        path.push_back(seg);
        dfs(s, idx + ln, path, res);
        path.pop_back();
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    vector<string> path, res;
    dfs(s, 0, path, res);
    if (res.empty()) cout << "EMPTY\\n";
    else for (auto& ip : res) cout << ip << '\\n';
    return 0;
}
""",
            },
            "c": """static void ip_dfs(const char* s, int n, int idx, int segIdx, int starts[4], int lens[4], char** res, int* rs) {
    if (segIdx == 4) {
        if (idx == n) {
            char* buf = (char*)malloc((size_t)(n + 5));
            int p = 0;
            for (int k = 0; k < 4; k++) {
                if (k) buf[p++] = '.';
                memcpy(buf + p, s + starts[k], (size_t)lens[k]);
                p += lens[k];
            }
            buf[p] = '\\0';
            res[(*rs)++] = buf;
        }
        return;
    }
    int rem = n - idx, left = 4 - segIdx;
    if (rem < left || rem > left * 3) return;
    int val = 0;
    for (int ln = 1; ln <= 3 && idx + ln <= n; ln++) {
        if (ln > 1 && s[idx] == '0') break;
        val = val * 10 + (s[idx + ln - 1] - '0');
        if (val > 255) break;
        starts[segIdx] = idx;
        lens[segIdx] = ln;
        ip_dfs(s, n, idx + ln, segIdx + 1, starts, lens, res, rs);
    }
}

char** restoreIpAddresses(char* s, int* returnSize) {
    *returnSize = 0;
    int n = (int)strlen(s);
    char** res = (char**)malloc(100 * sizeof(char*));
    int starts[4] = {0}, lens[4] = {0};
    ip_dfs(s, n, 0, 0, starts, lens, res, returnSize);
    return res;
}
""",
        },
    },
    {
        "id": 165,
        "slug": "compare-version-numbers",
        "title": "比较版本号",
        "difficulty": "MEDIUM",
        "category": "双指针",
        "vsCategory": "双指针 (Two Pointers)",
        "topic": "双指针/字符串",
        "desc": "给你两个版本号字符串 version1 和 version2，请你比较它们。版本号由 '.' 分隔的修订号组成，忽略前导零，缺失修订号视为 0。若 version1 < version2 返回 -1；> 返回 1；相等返回 0。",
        "acmInput": "第一行字符串 version1，第二行字符串 version2。",
        "acmOutput": "输出一个整数：-1、0 或 1。",
        "judge": "tokens",
        "explain": "双指针分别解析两个版本号中 '.' 分隔的每段修订号为整数（缺段视为 0），逐段比较即可。\n时间 O(m + n)，空间 O(1)。",
        "constraints": "1 <= version1.length, version2.length <= 500；仅包含数字和 '.'",
        "idea": [
            "设两个指针 i、j 分别从 version1 和 version2 开头出发。",
            "每次读取到下一个 '.' 或字符串结尾，把这一段累计为整数 x、y（已达结尾则为 0）。",
            "若 x != y 立即返回 1 或 -1；全部相等则返回 0。",
        ],
        "complexity": "时间 O(m + n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "compareVersion",
            "params": [
                {"name": "version1", "type": "string", "desc": "版本号 1"},
                {"name": "version2", "type": "string", "desc": "版本号 2"},
            ],
            "returns": "int",
            "returnsDesc": "-1 / 0 / 1",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "1.2\n1.10\n", "output": "-1\n"},
            {"input": "1.01\n1.001\n", "output": "0\n"},
            {"input": "1.0\n1.0.0.0\n", "output": "0\n"},
            {"input": "7.5.2.4\n7.5.3\n", "output": "-1\n"},
            {"input": "2.0.1\n2.0.0.9\n", "output": "1\n"},
        ],
        "coreTests": [
            {"args": ["1.2", "1.10"], "expected": -1},
            {"args": ["1.01", "1.001"], "expected": 0},
            {"args": ["1.0", "1.0.0.0"], "expected": 0},
            {"args": ["7.5.2.4", "7.5.3"], "expected": -1},
            {"args": ["2.0.1", "2.0.0.9"], "expected": 1},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def compareVersion(self, version1, version2):
        n, m = len(version1), len(version2)
        i = j = 0
        while i < n or j < m:
            x = y = 0
            while i < n and version1[i] != '.':
                x = x * 10 + ord(version1[i]) - 48
                i += 1
            while j < m and version2[j] != '.':
                y = y * 10 + ord(version2[j]) - 48
                j += 1
            if x != y:
                return 1 if x > y else -1
            i += 1
            j += 1
        return 0
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if len(data) < 2:
        return
    v1, v2 = data[0], data[1]
    n, m = len(v1), len(v2)
    i = j = 0
    while i < n or j < m:
        x = y = 0
        while i < n and v1[i] != '.':
            x = x * 10 + ord(v1[i]) - 48
            i += 1
        while j < m and v2[j] != '.':
            y = y * 10 + ord(v2[j]) - 48
            j += 1
        if x != y:
            print(1 if x > y else -1)
            return
        i += 1
        j += 1
    print(0)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int compareVersion(string version1, string version2) {
        int n = (int)version1.size(), m = (int)version2.size(), i = 0, j = 0;
        while (i < n || j < m) {
            long long x = 0, y = 0;
            while (i < n && version1[i] != '.') x = x * 10 + (version1[i++] - '0');
            while (j < m && version2[j] != '.') y = y * 10 + (version2[j++] - '0');
            if (x != y) return x > y ? 1 : -1;
            i++; j++;
        }
        return 0;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string v1, v2;
    if (!(cin >> v1 >> v2)) return 0;
    int n = (int)v1.size(), m = (int)v2.size(), i = 0, j = 0;
    while (i < n || j < m) {
        long long x = 0, y = 0;
        while (i < n && v1[i] != '.') x = x * 10 + (v1[i++] - '0');
        while (j < m && v2[j] != '.') y = y * 10 + (v2[j++] - '0');
        if (x != y) { cout << (x > y ? 1 : -1) << '\\n'; return 0; }
        i++; j++;
    }
    cout << 0 << '\\n';
    return 0;
}
""",
            },
            "c": """int compareVersion(char* version1, char* version2) {
    int n = (int)strlen(version1), m = (int)strlen(version2), i = 0, j = 0;
    while (i < n || j < m) {
        unsigned long long x = 0, y = 0;
        while (i < n && version1[i] != '.') x = x * 10 + (unsigned long long)(version1[i++] - '0');
        while (j < m && version2[j] != '.') y = y * 10 + (unsigned long long)(version2[j++] - '0');
        if (x != y) return x > y ? 1 : -1;
        i++; j++;
    }
    return 0;
}
""",
        },
    },
    {
        "id": 704,
        "slug": "binary-search",
        "title": "二分查找",
        "difficulty": "EASY",
        "category": "二分查找",
        "vsCategory": "二分查找 (Binary Search)",
        "topic": "二分",
        "desc": "给定一个 n 个元素有序的（升序）整型数组 nums 和一个目标值 target，搜索 nums 中的 target，如果目标值存在返回下标，否则返回 -1。",
        "acmInput": "第一行一个整数 n。\n第二行 n 个升序整数表示 nums。\n第三行一个整数 target。",
        "acmOutput": "输出 target 的下标，不存在输出 -1。",
        "judge": "tokens",
        "explain": "闭区间 [l, r] 标准二分查找，注意 mid = l + (r - l) // 2 避免溢出。\n时间 O(log n)，空间 O(1)。",
        "constraints": "1 <= n <= 10^4；数组元素互不重复且升序排列",
        "idea": [
            "维护闭区间 [l, r]，循环条件为 l <= r。",
            "比较 nums[mid] 与 target，相等返回 mid，小于则收缩左边界，大于则收缩右边界。",
            "循环结束仍未找到则返回 -1。",
        ],
        "complexity": "时间 O(log n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "search",
            "params": [
                {"name": "nums", "type": "int[]", "desc": "升序整型数组"},
                {"name": "target", "type": "int", "desc": "目标值"},
            ],
            "returns": "int",
            "returnsDesc": "目标下标或 -1",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "6\n-1 0 3 5 9 12\n9\n", "output": "4\n"},
            {"input": "6\n-1 0 3 5 9 12\n2\n", "output": "-1\n"},
            {"input": "1\n5\n5\n", "output": "0\n"},
            {"input": "1\n5\n-5\n", "output": "-1\n"},
            {"input": "5\n1 3 5 7 9\n1\n", "output": "0\n"},
        ],
        "coreTests": [
            {"args": [[-1, 0, 3, 5, 9, 12], 9], "expected": 4},
            {"args": [[-1, 0, 3, 5, 9, 12], 2], "expected": -1},
            {"args": [[5], 5], "expected": 0},
            {"args": [[5], -5], "expected": -1},
            {"args": [[1, 3, 5, 7, 9], 1], "expected": 0},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def search(self, nums, target):
        l, r = 0, len(nums) - 1
        while l <= r:
            mid = l + (r - l) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                l = mid + 1
            else:
                r = mid - 1
        return -1
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    nums = [int(x) for x in data[1:1 + n]]
    target = int(data[1 + n])
    l, r = 0, n - 1
    while l <= r:
        mid = l + (r - l) // 2
        if nums[mid] == target:
            print(mid)
            return
        if nums[mid] < target:
            l = mid + 1
        else:
            r = mid - 1
    print(-1)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int search(vector<int>& nums, int target) {
        int l = 0, r = (int)nums.size() - 1;
        while (l <= r) {
            int mid = l + (r - l) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] < target) l = mid + 1;
            else r = mid - 1;
        }
        return -1;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, target;
    if (!(cin >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    cin >> target;
    int l = 0, r = n - 1;
    while (l <= r) {
        int mid = l + (r - l) / 2;
        if (a[mid] == target) { cout << mid << '\\n'; return 0; }
        if (a[mid] < target) l = mid + 1;
        else r = mid - 1;
    }
    cout << -1 << '\\n';
    return 0;
}
""",
            },
            "c": """int search(int* nums, int numsSize, int target) {
    int l = 0, r = numsSize - 1;
    while (l <= r) {
        int mid = l + (r - l) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) l = mid + 1;
        else r = mid - 1;
    }
    return -1;
}
""",
        },
    },
    {
        "id": 69,
        "slug": "sqrtx",
        "title": "x 的平方根",
        "difficulty": "EASY",
        "category": "二分查找",
        "vsCategory": "二分查找 (Binary Search)",
        "topic": "二分",
        "desc": "给你一个非负整数 x，计算并返回 x 的算术平方根（只保留整数部分，小数部分将被舍去）。不允许使用内置指数函数或算符。",
        "acmInput": "一行一个非负整数 x。",
        "acmOutput": "输出一个整数，表示 floor(sqrt(x))。",
        "judge": "tokens",
        "explain": "在 [0, x] 上二分查找满足 mid * mid <= x 的最大整数 mid（C++/C 用 64 位整数或除法避免溢出）。\n时间 O(log x)，空间 O(1)。",
        "constraints": "0 <= x <= 2^31 - 1",
        "idea": [
            "单调性：若 mid * mid <= x，则所有更小的非负整数也都满足条件。",
            "在 [0, x] 区间内二分，不断更新满足 mid * mid <= x 的答案 ans。",
            "注意 C++/C 中 mid * mid 可能超过 int 范围，应使用 long long。",
        ],
        "complexity": "时间 O(log x)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "mySqrt",
            "params": [{"name": "x", "type": "int", "desc": "非负整数"}],
            "returns": "int",
            "returnsDesc": "平方根的整数部分",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "4\n", "output": "2\n"},
            {"input": "8\n", "output": "2\n"},
            {"input": "0\n", "output": "0\n"},
            {"input": "1\n", "output": "1\n"},
            {"input": "2147395599\n", "output": "46339\n"},
        ],
        "coreTests": [
            {"args": [4], "expected": 2},
            {"args": [8], "expected": 2},
            {"args": [0], "expected": 0},
            {"args": [1], "expected": 1},
            {"args": [2147395599], "expected": 46339},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def mySqrt(self, x):
        l, r, ans = 0, x, 0
        while l <= r:
            mid = (l + r) // 2
            if mid * mid <= x:
                ans = mid
                l = mid + 1
            else:
                r = mid - 1
        return ans
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    x = int(data[0])
    l, r, ans = 0, x, 0
    while l <= r:
        mid = (l + r) // 2
        if mid * mid <= x:
            ans = mid
            l = mid + 1
        else:
            r = mid - 1
    print(ans)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int mySqrt(int x) {
        long long l = 0, r = x, ans = 0;
        while (l <= r) {
            long long mid = l + (r - l) / 2;
            if (mid * mid <= x) { ans = mid; l = mid + 1; }
            else r = mid - 1;
        }
        return (int)ans;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long x;
    if (!(cin >> x)) return 0;
    long long l = 0, r = x, ans = 0;
    while (l <= r) {
        long long mid = l + (r - l) / 2;
        if (mid * mid <= x) { ans = mid; l = mid + 1; }
        else r = mid - 1;
    }
    cout << ans << '\\n';
    return 0;
}
""",
            },
            "c": """int mySqrt(int x) {
    long long l = 0, r = x, ans = 0;
    while (l <= r) {
        long long mid = l + (r - l) / 2;
        if (mid * mid <= x) { ans = mid; l = mid + 1; }
        else r = mid - 1;
    }
    return (int)ans;
}
""",
        },
    },
    {
        "id": 232,
        "slug": "implement-queue-using-stacks",
        "title": "用栈实现队列",
        "difficulty": "EASY",
        "category": "栈",
        "vsCategory": "栈 (Stack)",
        "topic": "栈/设计",
        "desc": "请你仅使用两个栈实现先入先出队列。队列应当支持一般队列支持的所有操作：push(x)、pop()、peek()、empty()。",
        "acmInput": "第一行一个整数 m 表示操作次数。\n接下来 m 行每行一个操作：push x、pop、peek 或 empty。",
        "acmOutput": "对于每个 pop、peek、empty 操作，各输出一行结果（bool 输出 true/false）。",
        "judge": "tokens",
        "explain": "双栈法：输入栈 in 接收 push，输出栈 out 负责 pop/peek。仅当 out 为空时把 in 的所有元素倒进 out。\n均摊时间 O(1)，空间 O(n)。",
        "constraints": "1 <= x <= 9；最多调用 100 次操作；保证 pop/peek 时队列非空",
        "idea": [
            "维护两个栈 in_st 和 out_st。",
            "push(x) 直接压入 in_st。",
            "pop/peek 前若 out_st 为空，将 in_st 元素逐个弹出并压入 out_st，即可恢复 FIFO 顺序。",
        ],
        "complexity": "push O(1)，pop/peek 均摊 O(1)，empty O(1)；空间 O(n)。",
        "core": {
            "kind": "ops",
            "className": "MyQueue",
            "ops": {
                "constructor": [],
                "methods": [
                    {"name": "push", "args": ["int"], "ret": "void"},
                    {"name": "pop", "args": [], "ret": "int"},
                    {"name": "peek", "args": [], "ret": "int"},
                    {"name": "empty", "args": [], "ret": "bool"},
                ],
            },
        },
        "acmTests": [
            {"input": "5\npush 1\npush 2\npeek\npop\nempty\n", "output": "1\n1\nfalse\n"},
            {"input": "3\npush 3\npop\nempty\n", "output": "3\ntrue\n"},
            {"input": "7\npush 1\npush 2\npop\npush 3\npeek\npop\npop\n", "output": "1\n2\n2\n3\n"},
            {"input": "1\nempty\n", "output": "true\n"},
            {"input": "6\npush 9\npush 8\npush 7\npop\npop\npeek\n", "output": "9\n8\n7\n"},
        ],
        "coreTests": [
            {"ops": ["MyQueue", "push", "push", "peek", "pop", "empty"], "args": [[], [1], [2], [], [], []], "expected": [None, None, None, 1, 1, False]},
            {"ops": ["MyQueue", "push", "pop", "empty"], "args": [[], [3], [], []], "expected": [None, None, 3, True]},
            {"ops": ["MyQueue", "push", "push", "pop", "push", "peek", "pop", "pop"], "args": [[], [1], [2], [], [3], [], [], []], "expected": [None, None, None, 1, None, 2, 2, 3]},
            {"ops": ["MyQueue", "empty"], "args": [[], []], "expected": [None, True]},
            {"ops": ["MyQueue", "push", "push", "push", "pop", "pop", "peek"], "args": [[], [9], [8], [7], [], [], []], "expected": [None, None, None, None, 9, 8, 7]},
        ],
        "solutions": {
            "python3": {
                "core": """class MyQueue:
    def __init__(self):
        self.in_st = []
        self.out_st = []

    def _move(self):
        if not self.out_st:
            while self.in_st:
                self.out_st.append(self.in_st.pop())

    def push(self, x):
        self.in_st.append(x)

    def pop(self):
        self._move()
        return self.out_st.pop()

    def peek(self):
        self._move()
        return self.out_st[-1]

    def empty(self):
        return not self.in_st and not self.out_st
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    m = int(data[0])
    i = 1
    in_st, out_st = [], []
    out = []
    def move():
        if not out_st:
            while in_st:
                out_st.append(in_st.pop())
    for _ in range(m):
        op = data[i]; i += 1
        if op == 'push':
            in_st.append(int(data[i])); i += 1
        elif op == 'pop':
            move(); out.append(str(out_st.pop()))
        elif op == 'peek':
            move(); out.append(str(out_st[-1]))
        elif op == 'empty':
            out.append('true' if (not in_st and not out_st) else 'false')
    if out:
        print('\\n'.join(out))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class MyQueue {
    stack<int> inSt, outSt;
    void move() {
        if (outSt.empty()) {
            while (!inSt.empty()) {
                outSt.push(inSt.top());
                inSt.pop();
            }
        }
    }
public:
    MyQueue() {}
    void push(int x) { inSt.push(x); }
    int pop() { move(); int v = outSt.top(); outSt.pop(); return v; }
    int peek() { move(); return outSt.top(); }
    bool empty() { return inSt.empty() && outSt.empty(); }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m;
    if (!(cin >> m)) return 0;
    stack<int> inSt, outSt;
    auto move = [&]() {
        if (outSt.empty()) {
            while (!inSt.empty()) { outSt.push(inSt.top()); inSt.pop(); }
        }
    };
    while (m--) {
        string op; cin >> op;
        if (op == "push") { int x; cin >> x; inSt.push(x); }
        else if (op == "pop") { move(); cout << outSt.top() << '\\n'; outSt.pop(); }
        else if (op == "peek") { move(); cout << outSt.top() << '\\n'; }
        else if (op == "empty") { cout << ((inSt.empty() && outSt.empty()) ? "true" : "false") << '\\n'; }
    }
    return 0;
}
""",
            },
            "c": """typedef struct {
    int inSt[256];
    int inTop;
    int outSt[256];
    int outTop;
} MyQueue;

MyQueue* myQueueCreate(void) {
    MyQueue* q = (MyQueue*)calloc(1, sizeof(MyQueue));
    return q;
}

static void myQueueMove(MyQueue* obj) {
    if (obj->outTop == 0) {
        while (obj->inTop > 0) obj->outSt[obj->outTop++] = obj->inSt[--obj->inTop];
    }
}

void myQueuePush(MyQueue* obj, int x) {
    obj->inSt[obj->inTop++] = x;
}

int myQueuePop(MyQueue* obj) {
    myQueueMove(obj);
    return obj->outSt[--obj->outTop];
}

int myQueuePeek(MyQueue* obj) {
    myQueueMove(obj);
    return obj->outSt[obj->outTop - 1];
}

bool myQueueEmpty(MyQueue* obj) {
    return obj->inTop == 0 && obj->outTop == 0;
}

void myQueueFree(MyQueue* obj) {
    free(obj);
}
""",
        },
    },
    {
        "id": 43,
        "slug": "multiply-strings",
        "title": "字符串相乘",
        "difficulty": "MEDIUM",
        "category": "普通数组",
        "vsCategory": "数组 (Array)",
        "topic": "数组/字符串",
        "desc": "给定两个以字符串形式表示的非负整数 num1 和 num2，返回它们的乘积（也以字符串形式表示）。不能使用内置的大整数库或直接转成整数。",
        "acmInput": "第一行字符串 num1，第二行字符串 num2。",
        "acmOutput": "输出一行字符串，表示两数之积。",
        "judge": "tokens",
        "explain": "模拟竖式乘法：num1[i] 与 num2[j] 的乘积贡献到位置 i+j+1，进位累加到 i+j，最后跳过前导零拼接。\n时间 O(m * n)，空间 O(m + n)。",
        "constraints": "1 <= num1.length, num2.length <= 200；只包含数字且无前导零（0 除外）",
        "idea": [
            "若任一操作数为 '0'，直接返回 '0'。",
            "开辟长度 m + n 的整数数组 pos，倒序双层循环累加 (d1 * d2) 到 pos[i+j+1] 并向 pos[i+j] 进位。",
            "跳过前导零后转为字符串输出。",
        ],
        "complexity": "时间 O(m * n)，空间 O(m + n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "multiply",
            "params": [
                {"name": "num1", "type": "string", "desc": "非负整数字符串 1"},
                {"name": "num2", "type": "string", "desc": "非负整数字符串 2"},
            ],
            "returns": "string",
            "returnsDesc": "乘积字符串",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "2\n3\n", "output": "6\n"},
            {"input": "123\n456\n", "output": "56088\n"},
            {"input": "0\n9876\n", "output": "0\n"},
            {"input": "999\n999\n", "output": "998001\n"},
            {"input": "123456789\n987654321\n", "output": "121932631112635269\n"},
        ],
        "coreTests": [
            {"args": ["2", "3"], "expected": "6"},
            {"args": ["123", "456"], "expected": "56088"},
            {"args": ["0", "9876"], "expected": "0"},
            {"args": ["999", "999"], "expected": "998001"},
            {"args": ["123456789", "987654321"], "expected": "121932631112635269"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def multiply(self, num1, num2):
        if num1 == '0' or num2 == '0':
            return '0'
        m, n = len(num1), len(num2)
        pos = [0] * (m + n)
        for i in range(m - 1, -1, -1):
            a = ord(num1[i]) - 48
            for j in range(n - 1, -1, -1):
                s = a * (ord(num2[j]) - 48) + pos[i + j + 1]
                pos[i + j + 1] = s % 10
                pos[i + j] += s // 10
        idx = 0
        while idx < len(pos) and pos[idx] == 0:
            idx += 1
        return ''.join(map(str, pos[idx:]))
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if len(data) < 2:
        return
    num1, num2 = data[0], data[1]
    if num1 == '0' or num2 == '0':
        print('0')
        return
    m, n = len(num1), len(num2)
    pos = [0] * (m + n)
    for i in range(m - 1, -1, -1):
        a = ord(num1[i]) - 48
        for j in range(n - 1, -1, -1):
            s = a * (ord(num2[j]) - 48) + pos[i + j + 1]
            pos[i + j + 1] = s % 10
            pos[i + j] += s // 10
    idx = 0
    while idx < len(pos) and pos[idx] == 0:
        idx += 1
    print(''.join(map(str, pos[idx:])))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    string multiply(string num1, string num2) {
        if (num1 == "0" || num2 == "0") return "0";
        int m = (int)num1.size(), n = (int)num2.size();
        vector<int> pos(m + n, 0);
        for (int i = m - 1; i >= 0; i--) {
            for (int j = n - 1; j >= 0; j--) {
                int s = (num1[i] - '0') * (num2[j] - '0') + pos[i + j + 1];
                pos[i + j + 1] = s % 10;
                pos[i + j] += s / 10;
            }
        }
        string res;
        for (int v : pos) if (!(res.empty() && v == 0)) res.push_back((char)('0' + v));
        return res.empty() ? "0" : res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string a, b;
    if (!(cin >> a >> b)) return 0;
    if (a == "0" || b == "0") { cout << "0\\n"; return 0; }
    int m = (int)a.size(), n = (int)b.size();
    vector<int> pos(m + n, 0);
    for (int i = m - 1; i >= 0; i--) {
        for (int j = n - 1; j >= 0; j--) {
            int s = (a[i] - '0') * (b[j] - '0') + pos[i + j + 1];
            pos[i + j + 1] = s % 10;
            pos[i + j] += s / 10;
        }
    }
    string res;
    for (int v : pos) if (!(res.empty() && v == 0)) res.push_back((char)('0' + v));
    cout << (res.empty() ? "0" : res) << '\\n';
    return 0;
}
""",
            },
            "c": """char* multiply(char* num1, char* num2) {
    if (strcmp(num1, "0") == 0 || strcmp(num2, "0") == 0) {
        char* z = (char*)malloc(2); z[0] = '0'; z[1] = '\\0'; return z;
    }
    int m = (int)strlen(num1), n = (int)strlen(num2);
    int* pos = (int*)calloc((size_t)(m + n), sizeof(int));
    for (int i = m - 1; i >= 0; i--) {
        for (int j = n - 1; j >= 0; j--) {
            int s = (num1[i] - '0') * (num2[j] - '0') + pos[i + j + 1];
            pos[i + j + 1] = s % 10;
            pos[i + j] += s / 10;
        }
    }
    int idx = 0;
    while (idx < m + n && pos[idx] == 0) idx++;
    int len = m + n - idx;
    char* res = (char*)malloc((size_t)(len + 1));
    for (int k = 0; k < len; k++) res[k] = (char)('0' + pos[idx + k]);
    res[len] = '\\0';
    free(pos);
    return res;
}
""",
        },
    },
    {
        "id": 8,
        "slug": "string-to-integer-atoi",
        "title": "字符串转换整数 (atoi)",
        "difficulty": "MEDIUM",
        "category": "技巧",
        "vsCategory": "技巧 (Bit Manipulation / Math)",
        "topic": "字符串/模拟",
        "desc": "请你来实现一个 myAtoi(string s) 函数，使其能将字符串转换成一个 32 位有符号整数：跳过前导空格，读取可选正负号，读入连续数字直到非数字字符或结尾，并将结果截断在 [-2^31, 2^31 - 1] 范围内。",
        "acmInput": "一行字符串 s（可能包含前导空格）。",
        "acmOutput": "输出一个 32 位有符号整数。",
        "judge": "tokens",
        "explain": "按规则线性扫描：去前导空格 → 判断符号 → 逐位累加数字并在溢出前截断到 INT_MAX / INT_MIN。\n时间 O(n)，空间 O(1)。",
        "constraints": "0 <= s.length <= 200；s 由英文字母、数字、空格、'+'、'-'、'.' 组成",
        "idea": [
            "依次跳过前导空格，读取最多一个 '+' 或 '-' 决定符号。",
            "遍历连续数字字符，在累加前判断是否会超过 2^31 - 1。",
            "若溢出则根据符号立即返回 2^31 - 1 或 -2^31。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "myAtoi",
            "params": [{"name": "s", "type": "string", "desc": "输入字符串"}],
            "returns": "int",
            "returnsDesc": "转换后的 32 位整数",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "42\n", "output": "42\n"},
            {"input": "   -042\n", "output": "-42\n"},
            {"input": "1337c0d3\n", "output": "1337\n"},
            {"input": "0-1\n", "output": "0\n"},
            {"input": "-91283472332\n", "output": "-2147483648\n"},
        ],
        "coreTests": [
            {"args": ["42"], "expected": 42},
            {"args": ["   -042"], "expected": -42},
            {"args": ["1337c0d3"], "expected": 1337},
            {"args": ["0-1"], "expected": 0},
            {"args": ["-91283472332"], "expected": -2147483648},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def myAtoi(self, s):
        n, i = len(s), 0
        while i < n and s[i] == ' ':
            i += 1
        sign = 1
        if i < n and s[i] in '+-':
            sign = -1 if s[i] == '-' else 1
            i += 1
        ans = 0
        INT_MAX, INT_MIN = (1 << 31) - 1, -(1 << 31)
        while i < n and '0' <= s[i] <= '9':
            ans = ans * 10 + ord(s[i]) - 48
            if sign == 1 and ans >= INT_MAX:
                return INT_MAX
            if sign == -1 and -ans <= INT_MIN:
                return INT_MIN
            i += 1
        return sign * ans
""",
                "acm": """import sys

def main():
    s = sys.stdin.readline().rstrip('\\r\\n')
    n, i = len(s), 0
    while i < n and s[i] == ' ':
        i += 1
    sign = 1
    if i < n and s[i] in '+-':
        sign = -1 if s[i] == '-' else 1
        i += 1
    ans = 0
    INT_MAX, INT_MIN = (1 << 31) - 1, -(1 << 31)
    while i < n and '0' <= s[i] <= '9':
        ans = ans * 10 + ord(s[i]) - 48
        if sign == 1 and ans >= INT_MAX:
            print(INT_MAX); return
        if sign == -1 and -ans <= INT_MIN:
            print(INT_MIN); return
        i += 1
    print(sign * ans)

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    int myAtoi(string s) {
        int n = (int)s.size(), i = 0;
        while (i < n && s[i] == ' ') i++;
        int sign = 1;
        if (i < n && (s[i] == '+' || s[i] == '-')) {
            sign = (s[i++] == '-') ? -1 : 1;
        }
        long long ans = 0;
        while (i < n && isdigit((unsigned char)s[i])) {
            ans = ans * 10 + (s[i++] - '0');
            if (sign == 1 && ans >= INT_MAX) return INT_MAX;
            if (sign == -1 && -ans <= INT_MIN) return INT_MIN;
        }
        return (int)(sign * ans);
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
    int n = (int)s.size(), i = 0;
    while (i < n && s[i] == ' ') i++;
    int sign = 1;
    if (i < n && (s[i] == '+' || s[i] == '-')) sign = (s[i++] == '-') ? -1 : 1;
    long long ans = 0;
    while (i < n && isdigit((unsigned char)s[i])) {
        ans = ans * 10 + (s[i++] - '0');
        if (sign == 1 && ans >= INT_MAX) { cout << INT_MAX << '\\n'; return 0; }
        if (sign == -1 && -ans <= INT_MIN) { cout << INT_MIN << '\\n'; return 0; }
    }
    cout << (int)(sign * ans) << '\\n';
    return 0;
}
""",
            },
            "c": """int myAtoi(char* s) {
    int i = 0;
    while (s[i] == ' ') i++;
    int sign = 1;
    if (s[i] == '+' || s[i] == '-') sign = (s[i++] == '-') ? -1 : 1;
    long long ans = 0;
    while (s[i] >= '0' && s[i] <= '9') {
        ans = ans * 10 + (s[i++] - '0');
        if (sign == 1 && ans >= INT_MAX) return INT_MAX;
        if (sign == -1 && -ans <= INT_MIN) return INT_MIN;
    }
    return (int)(sign * ans);
}
""",
        },
    },
    {
        "id": 151,
        "slug": "reverse-words-in-a-string",
        "title": "反转字符串中的单词",
        "difficulty": "MEDIUM",
        "category": "双指针",
        "vsCategory": "双指针 (Two Pointers)",
        "topic": "双指针/字符串",
        "desc": "给你一个字符串 s，请你反转字符串中单词的顺序。返回单词顺序颠倒且单词之间用单个空格连接的结果字符串，不含前导或尾随空格。",
        "acmInput": "一行字符串 s（可能含前导、尾随和连续多个空格）。",
        "acmOutput": "输出反转单词顺序后的字符串，单词间以单个空格分隔。",
        "judge": "tokens",
        "explain": "按空白分割出单词并反转拼接；若要求 C++ 原地实现，则先压缩多余空格，再整体反转、逐词反转。\n时间 O(n)，空间 O(n)（原地版 O(1)）。",
        "constraints": "1 <= s.length <= 10^4；s 至少包含一个单词",
        "idea": [
            "利用空白切分或双指针从后往前截取每个非空单词。",
            "将截取出的单词依次用单个空格拼接，自然去除多余空格。",
        ],
        "complexity": "时间 O(n)，空间 O(n)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "reverseWords",
            "params": [{"name": "s", "type": "string", "desc": "原始字符串"}],
            "returns": "string",
            "returnsDesc": "反转单词后的字符串",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "the sky is blue\n", "output": "blue is sky the\n"},
            {"input": "  hello world  \n", "output": "world hello\n"},
            {"input": "a good   example\n", "output": "example good a\n"},
            {"input": "single\n", "output": "single\n"},
            {"input": "  Bob    Loves  Alice   \n", "output": "Alice Loves Bob\n"},
        ],
        "coreTests": [
            {"args": ["the sky is blue"], "expected": "blue is sky the"},
            {"args": ["  hello world  "], "expected": "world hello"},
            {"args": ["a good   example"], "expected": "example good a"},
            {"args": ["single"], "expected": "single"},
            {"args": ["  Bob    Loves  Alice   "], "expected": "Alice Loves Bob"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def reverseWords(self, s):
        return ' '.join(reversed(s.split()))
""",
                "acm": """import sys

def main():
    s = sys.stdin.read()
    print(' '.join(reversed(s.split())))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    string reverseWords(string s) {
        vector<string> words;
        int n = (int)s.size(), i = 0;
        while (i < n) {
            while (i < n && s[i] == ' ') i++;
            int j = i;
            while (j < n && s[j] != ' ') j++;
            if (j > i) words.push_back(s.substr(i, j - i));
            i = j;
        }
        string res;
        for (int k = (int)words.size() - 1; k >= 0; k--) {
            if (!res.empty()) res.push_back(' ');
            res += words[k];
        }
        return res;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    vector<string> words;
    string w;
    while (cin >> w) words.push_back(w);
    for (int i = (int)words.size() - 1; i >= 0; i--) {
        if (i != (int)words.size() - 1) cout << ' ';
        cout << words[i];
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """char* reverseWords(char* s) {
    int n = (int)strlen(s);
    char* res = (char*)malloc((size_t)(n + 1));
    int pos = 0, i = n - 1;
    while (i >= 0) {
        while (i >= 0 && s[i] == ' ') i--;
        if (i < 0) break;
        int j = i;
        while (j >= 0 && s[j] != ' ') j--;
        if (pos > 0) res[pos++] = ' ';
        int len = i - j;
        memcpy(res + pos, s + j + 1, (size_t)len);
        pos += len;
        i = j - 1;
    }
    res[pos] = '\\0';
    return res;
}
""",
        },
    },
    {
        "id": 100294,
        "displayId": "LCR 140",
        "slug": "lian-biao-zhong-dao-shu-di-kge-jie-dian-lcof",
        "title": "训练计划 II",
        "codetopAlias": "剑指 Offer 22 · 链表中倒数第k个节点",
        "aliases": ["剑指 Offer 22", "LCR 140", "链表中倒数第k个节点", "100294"],
        "difficulty": "EASY",
        "category": "链表",
        "vsCategory": "链表 (Linked List)",
        "topic": "链表/快慢指针",
        "desc": "给定一个头节点为 head 的链表用于记录一系列核心肌群训练项目编号，请查找并返回倒数第 cnt 个训练项目编号对应的节点（即原《剑指 Offer 22. 链表中倒数第 k 个节点》）。",
        "acmInput": "第一行两个整数 n 和 cnt。\n第二行 n 个空格分隔的整数，表示链表节点值。",
        "acmOutput": "输出从倒数第 cnt 个节点开始到链表末尾的所有节点值，空格分隔。",
        "judge": "tokens",
        "explain": "快慢双指针：fast 先走 cnt 步，然后 fast 与 slow 同步前移，当 fast 为空时 slow 恰好指向倒数第 cnt 个节点。\n时间 O(n)，空间 O(1)。",
        "constraints": "1 <= n <= 100；1 <= cnt <= n",
        "idea": [
            "设 fast 和 slow 同时指向 head，先让 fast 前进 cnt 步。",
            "再让 fast 和 slow 每次各走 1 步，直到 fast 到达链表末尾（None）。",
            "此时 slow 恰好位于倒数第 cnt 个节点，直接返回 slow。",
        ],
        "complexity": "时间 O(n)，空间 O(1)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "trainingPlan",
            "params": [
                {"name": "head", "type": "list", "desc": "链表头节点"},
                {"name": "cnt", "type": "int", "desc": "倒数第 cnt 个"},
            ],
            "returns": "list",
            "returnsDesc": "倒数第 cnt 个节点作为头的新链表视图",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "5 2\n2 4 7 8 9\n", "output": "8 9\n"},
            {"input": "5 1\n1 2 3 4 5\n", "output": "5\n"},
            {"input": "5 5\n1 2 3 4 5\n", "output": "1 2 3 4 5\n"},
            {"input": "1 1\n42\n", "output": "42\n"},
            {"input": "4 3\n10 20 30 40\n", "output": "20 30 40\n"},
        ],
        "coreTests": [
            {"args": ["list:[2,4,7,8,9]", 2], "expected": "list:[8,9]"},
            {"args": ["list:[1,2,3,4,5]", 1], "expected": "list:[5]"},
            {"args": ["list:[1,2,3,4,5]", 5], "expected": "list:[1,2,3,4,5]"},
            {"args": ["list:[42]", 1], "expected": "list:[42]"},
            {"args": ["list:[10,20,30,40]", 3], "expected": "list:[20,30,40]"},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def trainingPlan(self, head, cnt):
        fast = slow = head
        for _ in range(cnt):
            fast = fast.next
        while fast:
            fast = fast.next
            slow = slow.next
        return slow
""",
                "acm": """import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n, cnt = int(data[0]), int(data[1])
    nums = data[2:2 + n]
    print(' '.join(nums[n - cnt:]))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
public:
    ListNode* trainingPlan(ListNode* head, int cnt) {
        ListNode *fast = head, *slow = head;
        for (int i = 0; i < cnt; i++) fast = fast->next;
        while (fast) {
            fast = fast->next;
            slow = slow->next;
        }
        return slow;
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, cnt;
    if (!(cin >> n >> cnt)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    for (int i = n - cnt; i < n; i++) {
        if (i > n - cnt) cout << ' ';
        cout << a[i];
    }
    cout << '\\n';
    return 0;
}
""",
            },
            "c": """struct ListNode* trainingPlan(struct ListNode* head, int cnt) {
    struct ListNode *fast = head, *slow = head;
    for (int i = 0; i < cnt; i++) fast = fast->next;
    while (fast) {
        fast = fast->next;
        slow = slow->next;
    }
    return slow;
}
""",
        },
    },
    {
        "id": 129,
        "slug": "sum-root-to-leaf-numbers",
        "title": "求根节点到叶节点数字之和",
        "difficulty": "MEDIUM",
        "category": "二叉树",
        "vsCategory": "二叉树 (Binary Tree)",
        "topic": "二叉树/DFS",
        "desc": "给你一个二叉树的根节点 root，树中每个节点都存放有一个 0 到 9 之间的数字。每条从根节点到叶节点的路径都代表一个数字，计算从根节点到叶节点生成的所有数字之和。",
        "acmInput": "一行输入二叉树的层序序列，空格分隔，空节点用 null 表示。",
        "acmOutput": "输出一个整数，表示所有根到叶路径数字之和。",
        "judge": "tokens",
        "explain": "自顶向下 DFS：携带当前路径累加值 acc = acc * 10 + node.val；到达叶子节点时返回 acc，否则返回左右子树之和。\n时间 O(n)，空间 O(h)。",
        "constraints": "节点数 [1, 1000]；0 <= Node.val <= 9；树深度不超过 10",
        "idea": [
            "定义 dfs(node, acc) 表示走到 node 前路径上的数值为 acc。",
            "更新 acc = acc * 10 + node.val；若为叶子节点直接返回 acc。",
            "否则递归返回 dfs(left, acc) + dfs(right, acc)。",
        ],
        "complexity": "时间 O(n)，空间 O(h)。",
        "core": {
            "kind": "function",
            "className": "Solution",
            "method": "sumNumbers",
            "params": [{"name": "root", "type": "tree", "desc": "二叉树根节点"}],
            "returns": "int",
            "returnsDesc": "路径数字之和",
            "mutates": -1,
        },
        "acmTests": [
            {"input": "1 2 3\n", "output": "25\n"},
            {"input": "4 9 0 5 1\n", "output": "1026\n"},
            {"input": "7\n", "output": "7\n"},
            {"input": "1 0 1\n", "output": "21\n"},
            {"input": "1 2 null 3 null 4\n", "output": "1234\n"},
        ],
        "coreTests": [
            {"args": ["tree:[1,2,3]"], "expected": 25},
            {"args": ["tree:[4,9,0,5,1]"], "expected": 1026},
            {"args": ["tree:[7]"], "expected": 7},
            {"args": ["tree:[1,0,1]"], "expected": 21},
            {"args": ["tree:[1,2,null,3,null,4]"], "expected": 1234},
        ],
        "solutions": {
            "python3": {
                "core": """class Solution:
    def sumNumbers(self, root):
        def dfs(node, acc):
            if not node:
                return 0
            acc = acc * 10 + node.val
            if not node.left and not node.right:
                return acc
            return dfs(node.left, acc) + dfs(node.right, acc)
        return dfs(root, 0)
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
    def dfs(node, acc):
        if not node: return 0
        acc = acc * 10 + node.val
        if not node.left and not node.right: return acc
        return dfs(node.left, acc) + dfs(node.right, acc)
    print(dfs(root, 0))

if __name__ == '__main__':
    main()
""",
            },
            "cpp": {
                "core": """class Solution {
    int dfs(TreeNode* node, int acc) {
        if (!node) return 0;
        acc = acc * 10 + node->val;
        if (!node->left && !node->right) return acc;
        return dfs(node->left, acc) + dfs(node->right, acc);
    }
public:
    int sumNumbers(TreeNode* root) {
        return dfs(root, 0);
    }
};
""",
                "acm": """#include <bits/stdc++.h>
using namespace std;

struct Node { int val; Node *left = nullptr, *right = nullptr; Node(int v): val(v) {} };
int dfs(Node* node, int acc) {
    if (!node) return 0;
    acc = acc * 10 + node->val;
    if (!node->left && !node->right) return acc;
    return dfs(node->left, acc) + dfs(node->right, acc);
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    vector<string> tok; string s;
    while (cin >> s) tok.push_back(s);
    if (tok.empty() || tok[0] == "null") { cout << 0 << '\\n'; return 0; }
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
    cout << dfs(root, 0) << '\\n';
    return 0;
}
""",
            },
            "c": """static int sum_dfs(struct TreeNode* node, int acc) {
    if (!node) return 0;
    acc = acc * 10 + node->val;
    if (!node->left && !node->right) return acc;
    return sum_dfs(node->left, acc) + sum_dfs(node->right, acc);
}

int sumNumbers(struct TreeNode* root) {
    return sum_dfs(root, 0);
}
""",
        },
    },
]
