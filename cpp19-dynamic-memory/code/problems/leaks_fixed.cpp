#include <print>
#include <vector>

void new_record() {
    int* record = new int{80};
    *record = 95;
    std::println("record: {}", *record);
    delete record;
}

void hand_over() {
    int* ada = new int{95};
    int* winner = ada;
    ada = nullptr;
    std::println("winner: {}", *winner);
    delete winner;
}

void last_place() {
    std::vector<int> scores(5);
    std::println("last: {}", scores.back());
}

int main() {
    new_record();
    hand_over();
    last_place();
}
