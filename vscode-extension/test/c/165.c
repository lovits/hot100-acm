int compareVersion(char* version1, char* version2) {
    int n = (int)strlen(version1), m = (int)strlen(version2), i = 0, j = 0;
    while (i < n || j < m) {
        unsigned long long x = 0, y = 0;
        while (i < n && version1[i] != '.') x = x * 10 + (unsigned long long)(version1[i++] - '0');
        while (j < m && version2[j] != '.') y = y * 10 + (unsigned long long)(version2[j++] - '0');
        if (x != y) return x > y ? 1 : -1;
        i++; j++;
    }
    return 0;
}
