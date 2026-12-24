#include <cstdlib>
#include <print>

int main() {
    void* block = std::malloc(5 * sizeof(int));
    int* scores = static_cast<int*>(block);
    scores[0] = 95;
    std::println("first: {}", scores[0]);
    std::free(block);
}
