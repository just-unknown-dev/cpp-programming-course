#include <fstream>
#include <print>
#include <string>

// How much memory this program uses right now (Linux).
int memory_mb() {
    std::ifstream status{"/proc/self/status"};
    std::string word;
    while (status >> word && word != "VmRSS:") {}
    int kb = 0;
    status >> kb;
    return kb / 1024;
}

int main() {
    int start = memory_mb();
    int* block = new int[10'000'000]{};
    int middle = memory_mb();
    for (int i = 0; i < 10'000'000; ++i) {
        int* one = new int{i};  // never given back
        block[i] = *one;
    }
    int end = memory_mb();
    std::println("one block: {} MB", middle - start);
    std::println("one by one: {} MB", end - middle);
    delete[] block;
}
