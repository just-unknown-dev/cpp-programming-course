#include <array>

// noipa, noinline: real calls, so no box is optimized away
[[gnu::noipa]] void use(const int*) {}

[[gnu::noinline]] void work() {
    std::array<int, 16> box = {};
    use(box.data());
}

int main() {
    for (int i = 0; i < 100'000'000; ++i) work();
}
