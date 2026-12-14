// MH4U Rust: calls the Rust side (rust/mh4u-bridge) once, when libmain.so is loaded.
// Built only when the build sets MH4U_RUST_LIB (see CMakeLists.txt).
extern "C" void mh4u_rust_hello(void);

namespace {
struct RustHello {
    RustHello() { mh4u_rust_hello(); }
} g_rust_hello;
}  // namespace
