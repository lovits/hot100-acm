int widthOfBinaryTree(struct TreeNode* root) {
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
