#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    int* p = v.data();
    return p[3];  // one past the end: AddressSanitizer reports a heap-buffer-overflow
}
