#include <print>
#include <string>
#include <utility>

class Board {
public:
    void play(int i, char who) { cells_[i] = who; }
    void print() const { std::println("{}", cells_); }

private:
    std::string cells_ = ".........";
};

int main() {
    Board board;
    Board next = board;
    next.play(4, 'X');
    board = std::move(next);
    board.print();
}
