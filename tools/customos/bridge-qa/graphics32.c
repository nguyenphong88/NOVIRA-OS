/* dev23 Live only. No development headers or crt for i386 on the QA CD.
 * Link against the extracted libraries. The loader has initialized libc.
 * Check a real OpenGL context via EGL/X11, not merely the existence of files.
 */
extern void *XOpenDisplay(const char *);
extern void *eglGetDisplay(void *);
extern unsigned eglInitialize(void *, int *, int *);
extern unsigned eglBindAPI(unsigned);
extern unsigned eglChooseConfig(void *, const int *, void **, int, int *);
extern void *eglCreatePbufferSurface(void *, void *, const int *);
extern void *eglCreateContext(void *, void *, void *, const int *);
extern unsigned eglMakeCurrent(void *, void *, void *, void *);
extern const unsigned char *glGetString(unsigned);
extern void glClearColor(float, float, float, float);
extern void glClear(unsigned);
extern void glReadPixels(int, int, int, int, unsigned, unsigned, void *);
extern int printf(const char *, ...);
extern void exit(int);

__attribute__((force_align_arg_pointer)) void _start(void)
{
    const int config[] = {0x3033, 1, 0x3040, 8, 0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3038};
    const int size[] = {0x3057, 4, 0x3056, 4, 0x3038};
    unsigned char pixel[4] = {0};
    int major, minor, n;
    void *cfg, *display = XOpenDisplay(0);
    if (!display) exit(11);
    printf("X11_OK bits=%u\n", (unsigned)sizeof(display) * 8);
    void *egl = eglGetDisplay(display);
    if (!egl || !eglInitialize(egl, &major, &minor)) exit(12);
    printf("EGL_OK %d.%d\n", major, minor);
    if (!eglBindAPI(0x30A2) || !eglChooseConfig(egl, config, &cfg, 1, &n) || n != 1) exit(13);
    void *surface = eglCreatePbufferSurface(egl, cfg, size);
    void *ctx = eglCreateContext(egl, cfg, 0, 0);
    if (!ctx || !surface || !eglMakeCurrent(egl, surface, surface, ctx)) exit(14);
    printf("RENDERER %s\n", glGetString(0x1F01));
    glClearColor(0, 1, 0, 1);
    glClear(0x4000);
    glReadPixels(1, 1, 1, 1, 0x1908, 0x1401, pixel);
    if (pixel[0] || pixel[1] != 255 || pixel[2]) exit(15);
    printf("GL_READBACK_OK\n");
    exit(0);
}
