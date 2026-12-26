char* reverseWords(char* s) {
    int n = (int)strlen(s);
    char* res = (char*)malloc((size_t)(n + 1));
    int pos = 0, i = n - 1;
    while (i >= 0) {
        while (i >= 0 && s[i] == ' ') i--;
        if (i < 0) break;
        int j = i;
        while (j >= 0 && s[j] != ' ') j--;
        if (pos > 0) res[pos++] = ' ';
        int len = i - j;
        memcpy(res + pos, s + j + 1, (size_t)len);
        pos += len;
        i = j - 1;
    }
    res[pos] = '\0';
    return res;
}
