#include "checks.hpp"

namespace {
    bool is_valid(int score) {
        return score >= 0 && score <= 100;
    }
}

bool good_score(int score) {
    return is_valid(score);
}
