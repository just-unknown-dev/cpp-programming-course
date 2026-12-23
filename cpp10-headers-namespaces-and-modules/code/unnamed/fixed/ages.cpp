#include "checks.hpp"

namespace {
    bool is_valid(int age) {
        return age >= 0 && age <= 150;
    }
}

bool good_age(int age) {
    return is_valid(age);
}
