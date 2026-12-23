#include <print>

namespace us {
    constexpr int first_floor = 0;  // street level
}

namespace uk {
    constexpr int first_floor = 1;  // one flight up
}

int main() {
    std::println("US: {} flights up", us::first_floor);
    std::println("UK: {} flight up", uk::first_floor);
}
