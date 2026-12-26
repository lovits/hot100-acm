static void qsort3_c(int* a, int l, int r, unsigned int* seed) {
    if (l >= r) return;
    *seed = (*seed) * 1664525u + 1013904223u;
    int pivot = a[l + (int)((*seed) % (unsigned int)(r - l + 1))];
    int lt = l, i = l, gt = r;
    while (i <= gt) {
        if (a[i] < pivot) { int t = a[lt]; a[lt++] = a[i]; a[i++] = t; }
        else if (a[i] > pivot) { int t = a[i]; a[i] = a[gt]; a[gt--] = t; }
        else i++;
    }
    qsort3_c(a, l, lt - 1, seed);
    qsort3_c(a, gt + 1, r, seed);
}

int* sortArray(int* nums, int numsSize, int* returnSize) {
    unsigned int seed = 20261226u;
    int* res = (int*)malloc((size_t)(numsSize > 0 ? numsSize : 1) * sizeof(int));
    for (int i = 0; i < numsSize; i++) res[i] = nums[i];
    if (numsSize > 1) qsort3_c(res, 0, numsSize - 1, &seed);
    *returnSize = numsSize;
    return res;
}
