int** zigzagLevelOrder(struct TreeNode* root, int* returnSize, int** returnColumnSizes) {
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
