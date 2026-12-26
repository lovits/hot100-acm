int rand10(void) {
    while (1) {
        int idx = (rand7() - 1) * 7 + rand7();
        if (idx <= 40) return (idx - 1) % 10 + 1;
    }
}
