#include <string.h>
static inline int strcpy_s(char *d, size_t n, const char *s)
{
    if (strlen(s) >= n) return 1;
    strcpy(d, s);
    return 0;
}
