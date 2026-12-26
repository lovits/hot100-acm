int calculate(char* s) {
    int n = (int)strlen(s);
    long long* st = (long long*)malloc((size_t)(n + 1) * sizeof(long long));
    int top = 0;
    long long num = 0;
    char sign = '+';
    for (int i = 0; i < n; i++) {
        char ch = s[i];
        if (ch >= '0' && ch <= '9') num = num * 10 + (ch - '0');
        if (ch == '+' || ch == '-' || ch == '*' || ch == '/' || i == n - 1) {
            if (sign == '+') st[top++] = num;
            else if (sign == '-') st[top++] = -num;
            else if (sign == '*') st[top - 1] *= num;
            else if (sign == '/') st[top - 1] /= num;
            sign = ch;
            num = 0;
        }
    }
    long long ans = 0;
    for (int i = 0; i < top; i++) ans += st[i];
    free(st);
    return (int)ans;
}
