int minSubArrayLen(int target, int* nums, int numsSize) {
    int l = 0, s = 0, ans = numsSize + 1;
    for (int r = 0; r < numsSize; r++) {
        s += nums[r];
        while (s >= target) {
            if (r - l + 1 < ans) ans = r - l + 1;
            s -= nums[l++];
        }
    }
    return ans > numsSize ? 0 : ans;
}
