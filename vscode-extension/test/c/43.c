char* multiply(char* num1, char* num2) {
    if (strcmp(num1, "0") == 0 || strcmp(num2, "0") == 0) {
        char* z = (char*)malloc(2); z[0] = '0'; z[1] = '\0'; return z;
    }
    int m = (int)strlen(num1), n = (int)strlen(num2);
    int* pos = (int*)calloc((size_t)(m + n), sizeof(int));
    for (int i = m - 1; i >= 0; i--) {
        for (int j = n - 1; j >= 0; j--) {
            int s = (num1[i] - '0') * (num2[j] - '0') + pos[i + j + 1];
            pos[i + j + 1] = s % 10;
            pos[i + j] += s / 10;
        }
    }
    int idx = 0;
    while (idx < m + n && pos[idx] == 0) idx++;
    int len = m + n - idx;
    char* res = (char*)malloc((size_t)(len + 1));
    for (int k = 0; k < len; k++) res[k] = (char)('0' + pos[idx + k]);
    res[len] = '\0';
    free(pos);
    return res;
}
