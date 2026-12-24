void add_bonus(int* score) { *score += 5; }

int main() {
    int ada = 40;
    const int* look = &ada;
    add_bonus(look);
}
