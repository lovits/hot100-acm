int* preorderTraversal(struct TreeNode* root, int* returnSize) {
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
