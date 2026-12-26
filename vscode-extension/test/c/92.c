struct ListNode* reverseBetween(struct ListNode* head, int left, int right) {
    struct ListNode dummy = {0, head};
    struct ListNode* pre = &dummy;
    for (int i = 0; i < left - 1; i++) pre = pre->next;
    struct ListNode* cur = pre->next;
    for (int i = 0; i < right - left; i++) {
        struct ListNode* nxt = cur->next;
        cur->next = nxt->next;
        nxt->next = pre->next;
        pre->next = nxt;
    }
    return dummy.next;
}
