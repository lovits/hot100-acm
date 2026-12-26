static void ps_dfs(struct TreeNode* node, int rem, int* path, int depth, int** res, int* cols, int* rs) {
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
