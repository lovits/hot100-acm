char* longestCommonPrefix(char** strs, int strsSize) {
    if (strsSize == 0) {
        char* e = (char*)malloc(1); e[0] = '\0'; return e;
    }
    int len = (int)strlen(strs[0]);
    int prefix = len;
    for (int i = 0; i < len; i++) {
        for (int k = 1; k < strsSize; k++) {
            if (strs[k][i] != strs[0][i]) { prefix = i; goto done; }
        }
    }
done:;
    char* res = (char*)malloc((size_t)(prefix + 1));
    memcpy(res, strs[0], (size_t)prefix);
    res[prefix] = '\0';
    return res;
}
