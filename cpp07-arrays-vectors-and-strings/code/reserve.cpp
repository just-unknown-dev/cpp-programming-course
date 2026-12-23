#include <print>
#include <vector>

int main() {
    std::vector<int> v;
    std::size_t cap = 0;
    v.reserve(1000);
    for (int i = 1; i <= 1000; ++i) {
        v.push_back(i);
        if (v.capacity() == cap) { continue; }
        cap = v.capacity();
        std::println("size {}, capacity {}", v.size(), cap);
    }
}
