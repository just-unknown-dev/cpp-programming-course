#include <print>

struct Door {
    Door();
    ~Door();
};

int visit(bool in_a_hurry);

Door::Door() { std::println("the door opens"); }
Door::~Door() { std::println("the door closes"); }

void talk() { std::println("a cup of tea"); }

int main() {
    std::println("{}", visit(true));
    std::println("{}", visit(false));
}
