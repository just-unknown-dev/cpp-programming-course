#include <array>
#include <print>

std::array guests = {12, 47, 63, 80};

bool on_list(int id) {
    for (int i = 0; i <= 4; ++i) {
        if (guests[i] == id) return true;
    }
    return false;
}

int main() {
    std::println("99: {}", on_list(99));
}
