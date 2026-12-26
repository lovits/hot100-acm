static int bal_h(struct TreeNode* node) {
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
