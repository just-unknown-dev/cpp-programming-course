int main() {
    int* p = new int[100];
    p[0] = 1;
    return 0;  // never deleted: LeakSanitizer reports 400 bytes leaked
}
