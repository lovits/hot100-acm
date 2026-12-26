static void ip_dfs(const char* s, int n, int idx, int segIdx, int starts[4], int lens[4], char** res, int* rs) {
    if (segIdx == 4) {
        if (idx == n) {
            char* buf = (char*)malloc((size_t)(n + 5));
            int p = 0;
            for (int k = 0; k < 4; k++) {
                if (k) buf[p++] = '.';
                memcpy(buf + p, s + starts[k], (size_t)lens[k]);
                p += lens[k];
            }
            buf[p] = '\0';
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
