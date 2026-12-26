static int sum_dfs(struct TreeNode* node, int acc) {
    if (!node) return 0;
    acc = acc * 10 + node->val;
    if (!node->left && !node->right) return acc;
    return sum_dfs(node->left, acc) + sum_dfs(node->right, acc);
}

int sumNumbers(struct TreeNode* root) {
    return sum_dfs(root, 0);
}
