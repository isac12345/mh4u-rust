#pragma once
// Pengganti diag.h Khorne untuk uji: tidak melakukan apa-apa.
#include <map>
#include <string>
inline std::map<std::string, std::string> diag_read_ini(const std::string&) { return {}; }
inline void diag_log_changes(const char*, const std::map<std::string, std::string>&, const std::map<std::string, std::string>&) {}
