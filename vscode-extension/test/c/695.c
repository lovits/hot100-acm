int maxAreaOfIsland(int** grid, int gridSize, int* gridColSize) {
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
