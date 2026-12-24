#include <print>

struct Owner {
    int* note;
    Owner(int value) { note = new int{value}; }
    ~Owner() { delete note; }
};

int main() {
    Owner ada{95};
    Owner winner = ada;
    std::println("winner: {}", *winner.note);
}
