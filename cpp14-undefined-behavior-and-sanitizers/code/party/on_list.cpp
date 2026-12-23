#include "on_list.hpp"

int guests[4] = {12, 47, 63, 80};

bool on_list(int id) {
    for (int i = 0; i <= 4; ++i) {
        if (guests[i] == id) return true;
    }
    return false;
}
