#include <print>

struct Clock {
    int hour;
    int minute;

    void tick() { ++minute; }
    void print() const {
        std::println("{:02}:{:02}", hour, minute);
    }
};

int main() {
    Clock wall{23, 59};
    wall.tick();
    wall.print();
    wall = {25, 61};
    wall.print();
}
