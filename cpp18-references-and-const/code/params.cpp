int by_pointer(const int* score) { return *score + 5; }

int by_reference(const int& score) { return score + 5; }

int without_const(int& score) { return score + 5; }
