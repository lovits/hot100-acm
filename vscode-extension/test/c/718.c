int findLength(int* nums1, int nums1Size, int* nums2, int nums2Size) {
    int* dp = (int*)calloc((size_t)(nums2Size + 1), sizeof(int));
    int best = 0;
    for (int i = 0; i < nums1Size; i++) {
        for (int j = nums2Size; j >= 1; j--) {
            if (nums1[i] == nums2[j - 1]) {
                dp[j] = dp[j - 1] + 1;
                if (dp[j] > best) best = dp[j];
            } else {
                dp[j] = 0;
            }
        }
    }
    free(dp);
    return best;
}
