#include <print>

int main() {
    int* p = nullptr;
    if (p != nullptr) {
        std::println("score: {}", *p);
    } else {
        std::println("no score");
    }
}
