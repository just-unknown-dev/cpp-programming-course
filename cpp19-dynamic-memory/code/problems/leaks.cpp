#include <print>

int* make_scores(int n) { return new int[n]{}; }

void new_record() {
    int* record = new int{80};
    record = new int{95};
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
    int* scores = make_scores(5);
    std::println("last: {}", scores[4]);
}

int main() {
    new_record();
    hand_over();
    last_place();
}
