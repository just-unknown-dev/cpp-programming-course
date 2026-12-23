#include <print>

int main(int argc, char* argv[]) {
    std::println("argc = {}", argc);
    for (int i = 0; i < argc; ++i) {
        std::println("{}: {}", i, argv[i]);
    }
}
