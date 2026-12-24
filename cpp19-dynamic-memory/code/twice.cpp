#include <print>

int main() {
    int* ada = new int{95};
    int* winner = ada;
    delete ada;
    ada = nullptr;
    delete ada;
    std::println("so far, so good");
    delete winner;
}
