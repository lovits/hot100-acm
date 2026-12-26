char* addStrings(char* num1, char* num2) {
    int i = (int)strlen(num1) - 1, j = (int)strlen(num2) - 1, carry = 0, len = 0;
    int cap = (i > j ? i : j) + 3;
    char* res = (char*)malloc((size_t)cap);
    while (i >= 0 || j >= 0 || carry) {
        int s = carry;
        if (i >= 0) s += num1[i--] - '0';
        if (j >= 0) s += num2[j--] - '0';
        res[len++] = (char)('0' + s % 10);
        carry = s / 10;
    }
    for (int l = 0, r = len - 1; l < r; l++, r--) {
        char t = res[l]; res[l] = res[r]; res[r] = t;
    }
    res[len] = '\0';
    return res;
}
