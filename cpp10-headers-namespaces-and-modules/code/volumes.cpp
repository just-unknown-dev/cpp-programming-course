#include <print>
using std::println;

namespace game::music {
    int volume = 3;
}

namespace game::effects {
    int volume = 8;
}

int main() {
    println("music:   {}", game::music::volume);
    println("effects: {}", game::effects::volume);

    namespace fx = game::effects;
    println("effects: {}", fx::volume);
}
