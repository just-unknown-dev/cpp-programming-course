#include <cassert>
#include <print>

class Clock {
public:
    Clock(int hour, int minute)
        : minutes_{hour * 60 + minute} {
        assert(0 <= hour && hour < 24);
        assert(0 <= minute && minute < 60);
    }
    void tick() { minutes_ = (minutes_ + 1) % (24 * 60); }
    void print() const {
        std::println("{:02}:{:02}",
                     minutes_ / 60, minutes_ % 60);
    }

private:
    int minutes_;  // since midnight
};

int main() {
    Clock wall{23, 59};
    wall.tick();
    wall.print();
    wall = {25, 61};
    wall.print();
}
