#include <vector>

int get(const std::vector<int>& v, std::size_t i) {
    return v[i];
}

int get_checked(const std::vector<int>& v, std::size_t i) {
    return v.at(i);
}
