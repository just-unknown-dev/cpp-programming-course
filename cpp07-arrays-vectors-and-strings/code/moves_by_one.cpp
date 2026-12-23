#include <print>
#include <vector>

int main() {
    std::vector<int> v;
    std::size_t moved = 0;
    for (int i = 0; i < 1000; ++i) {
        if (v.size() == v.capacity()) { moved += v.size(); }
        v.reserve(v.size() + 1);  // room for one more
        v.push_back(i);
    }
    std::println("{} items moved", moved);
}
