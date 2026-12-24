#include "scores.hpp"

Scores&& say_move(Scores& scores) {
    return std::move(scores);
}
Scores& say_nothing(Scores& scores) {
    return scores;
}

Scores move_scores(Scores& scores) {
    return std::move(scores);
}
Scores copy_scores(const Scores& scores) {
    return scores;
}

int main() {}
