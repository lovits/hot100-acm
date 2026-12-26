int maximalSquare(char** matrix, int matrixSize, int* matrixColSize) {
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
