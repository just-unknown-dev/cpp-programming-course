#include <stdio.h>

typedef struct {
    int top;
    int bottom;
} Fraction;

int fraction_percent(const Fraction* self) {
    return 100 * self->top / self->bottom;
}

int main(void) {
    Fraction cake = {3, 4};
    printf("%d%%\n", fraction_percent(&cake));
}
