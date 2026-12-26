static int cmp_largest(const void* a, const void* b) {
    const char* x = *(const char* const*)a;
    const char* y = *(const char* const*)b;
    char xy[32], yx[32];
    strcpy(xy, x); strcat(xy, y);
    strcpy(yx, y); strcat(yx, x);
    return strcmp(yx, xy);
}

char* largestNumber(int* nums, int numsSize) {
    char** strs = (char**)malloc((size_t)numsSize * sizeof(char*));
    int total = 0;
    for (int i = 0; i < numsSize; i++) {
        strs[i] = (char*)malloc(16);
        sprintf(strs[i], "%d", nums[i]);
        total += (int)strlen(strs[i]);
    }
    qsort(strs, (size_t)numsSize, sizeof(char*), cmp_largest);
    char* res = (char*)malloc((size_t)(total + 2));
    if (strs[0][0] == '0') {
        strcpy(res, "0");
    } else {
        res[0] = '\0';
        for (int i = 0; i < numsSize; i++) strcat(res, strs[i]);
    }
    for (int i = 0; i < numsSize; i++) free(strs[i]);
    free(strs);
    return res;
}
