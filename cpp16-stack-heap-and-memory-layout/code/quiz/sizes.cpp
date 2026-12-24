#include <print>
#include <string>

struct One {
    bool won;
    int points;
    bool lost;
};

struct Two {
    int points;
    bool won;
    bool lost;
};

struct Three {
    std::string name;
    int age;
};

int main() {
    std::println("One:   {} bytes", sizeof(One));
    std::println("Two:   {} bytes", sizeof(Two));
    std::println("Three: {} bytes", sizeof(Three));
}
