#include <print>

int length(char* word) {
    int count = 0;
    while (*word != '\0') {
        ++word;
        ++count;
    }
    return count;
}

int main(int argc, char* argv[]) {
    for (int i = 1; i < argc; ++i) {
        std::println("{}: {}", argv[i], length(argv[i]));
    }
}
