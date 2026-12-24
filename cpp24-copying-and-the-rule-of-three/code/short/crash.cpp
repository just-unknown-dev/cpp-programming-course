#include <print>

struct Scores {
    int* data = new int[3]{95, 80, 72};
    ~Scores() { delete[] data; }
};

int main() {
    Scores a;
    Scores b = a;
    std::println("so far, so good");
}
