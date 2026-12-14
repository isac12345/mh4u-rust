// Pelaksana operasi lewat API publik app_settings.h. Dikompilasi dua kali:
// dengan app_settings.cpp asli (pembanding) dan yang sudah ditambal (-DMH4U_RUST=1, Rust).
// Pemakaian: driver <berkas.ini> <berkas-operasi>   (berkas.ini harus bernama mh4u-app.ini)
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>

#include "app_settings.h"

static std::vector<std::string> fields(const std::string& s) {
    std::vector<std::string> v;
    size_t a = 0;
    for (;;) {
        const size_t b = s.find('\t', a);
        v.push_back(s.substr(a, b == std::string::npos ? b : b - a));
        if (b == std::string::npos) break;
        a = b + 1;
    }
    return v;
}

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    std::string ini = argv[1];
    app_settings_init(ini.substr(0, ini.rfind('/')));
    std::ifstream ops(argv[2], std::ios::binary);
    std::string line;
    while (std::getline(ops, line)) {
        if (line.empty()) continue;
        const auto f = fields(line);
        if (f[0] == "get") {
            const std::string v = app_setting(f[1].c_str(), f[2].c_str(), f[3]);
            std::printf("get\t");
            std::fwrite(v.data(), 1, v.size(), stdout);
            std::printf("\n");
        } else if (f[0] == "geti") {
            std::printf("geti\t%d\n", app_setting_int(f[1].c_str(), f[2].c_str(), std::atoi(f[3].c_str())));
        } else if (f[0] == "getb") {
            std::printf("getb\t%d\n", app_setting_bool(f[1].c_str(), f[2].c_str(), f[3] == "1") ? 1 : 0);
        } else if (f[0] == "set") {
            app_setting_set(f[1].c_str(), f[2].c_str(), f[3]);
        } else if (f[0] == "rm") {
            app_setting_remove(f[1].c_str(), f[2].c_str());
        } else if (f[0] == "save") {
            std::string err;
            if (app_settings_save(&err))
                std::printf("save\tok\n");
            else
                std::printf("save\t%s\n", err.c_str());
        } else if (f[0] == "reload") {
            app_settings_reload();
        } else if (f[0] == "version") {
            std::printf("version\t%u\n", app_settings_version());
        }
    }
    return 0;
}
