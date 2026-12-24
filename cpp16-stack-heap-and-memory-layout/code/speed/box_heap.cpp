#include <vector>

// noipa, noinline: real calls, so no box is optimized away
[[gnu::noipa]] void use(const int*) {}

[[gnu::noinline]] void work() {
    std::vector<int> box(16);
    use(box.data());
}

int main() {
    for (int i = 0; i < 100'000'000; ++i) work();
}
