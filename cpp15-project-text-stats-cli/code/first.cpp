#include <algorithm>
#include <iostream>
#include <map>
#include <print>
#include <string>
#include <vector>

struct Entry {
    std::string word;
    int count = 0;
};

bool before(const Entry& a, const Entry& b) {
    if (a.count != b.count) return a.count > b.count;
    return a.word < b.word;
}

int main() {
    std::map<std::string, int> counts;
    std::string word;
    while (std::cin >> word) ++counts[word];

    std::vector<Entry> list;
    for (const auto& [text, count] : counts) {
        list.push_back({text, count});
    }
    std::ranges::sort(list, before);
    if (list.size() > 5) list.resize(5);
    for (const Entry& e : list) {
        std::println("{:3}  {}", e.count, e.word);
    }
}
