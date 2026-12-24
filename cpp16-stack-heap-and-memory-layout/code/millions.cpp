#include <fstream>
#include <print>
#include <string>
#include <vector>

struct Item {
    char grade;
    double price;
    int count;
};

int main() {
    std::vector<Item> items(10'000'000);
    std::println("{} bytes", items.size() * sizeof(Item));
    std::ifstream status("/proc/self/status");
    std::string line;
    while (std::getline(status, line))
        if (line.starts_with("VmRSS"))
            std::println("{}", line);
}
