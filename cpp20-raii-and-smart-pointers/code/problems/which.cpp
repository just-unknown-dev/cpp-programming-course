#include <memory>
#include <print>
#include <string>
#include <vector>

struct Level {
    int number;
    ~Level() { std::println("level {} is gone", number); }
};

struct Photo {
    ~Photo() { std::println("the photo is gone"); }
};

struct Album { std::shared_ptr<Photo> photo; };

// 3: it only looks
void print_name(const std::string& name) {
    std::println("{}", name);
}

int main() {
    // 1: how many is only known while it runs
    int n = 30;
    std::vector<int> scores(n);
    std::println("{} scores", scores.size());

    // 2: one owner, replaced by the next one
    auto level = std::make_unique<Level>(1);
    level = std::make_unique<Level>(2);

    print_name("Grace");

    // 4: it goes with the last album
    auto photo = std::make_shared<Photo>();
    std::vector<Album> albums = {{photo}, {photo}, {photo}};
    photo.reset();
    std::println("owners: {}", albums[0].photo.use_count());
    albums.clear();
}
