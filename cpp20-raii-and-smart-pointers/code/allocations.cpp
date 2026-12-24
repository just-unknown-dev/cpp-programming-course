#include <cstdlib>
#include <memory>
#include <print>

struct Light { bool on = true; };

int lockers = 0;  // how many were asked for

void* operator new(std::size_t bytes) {
    ++lockers;
    if (void* place = std::malloc(bytes)) return place;
    std::abort();  // no room left
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept {
    std::free(p);
}

int main() {
    lockers = 0;
    std::shared_ptr<Light> by_hand{new Light};
    std::println("new Light:   {} lockers", lockers);
    lockers = 0;
    auto together = std::make_shared<Light>();
    std::println("make_shared: {} locker", lockers);
}
