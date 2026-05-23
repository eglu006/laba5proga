#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
#include "t4_MAIN.h"
#include <windows.h>


namespace fs = std::filesystem;

BOOL APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID lpReserved) {
    return TRUE;
}

struct SortConfig {
    int column;  //номер колонки
    bool desc;  //по возрастанию или нет
};

size_t file_size(const std::string& filename) {
    std::ifstream file(filename, std::ios::binary | std::ios::ate);
    return file.tellg();
}

std::vector<std::string> parse(const std::string& s) {
    std::vector<std::string> out;
    std::string cur;
    bool q = false;

    for (char c : s) {
        if (c == '"') {
            q = !q;
        }
        else if (c == ',' && !q) {
            out.push_back(cur);
            cur.clear();
        }
        else {
            cur += c;
        }
    }
    out.push_back(cur);
    return out;
}

std::string key(const std::string& line, const SortConfig& cfg) {
    auto f = parse(line);
    if (cfg.column >= (int)f.size())
        return "0";
    std::string k = f[cfg.column];
    size_t start = k.find_first_not_of(" \t\r\n");
    if (start == std::string::npos)
        return "0";
    size_t end = k.find_last_not_of(" \t\r\n");
    k.erase(end + 1);
    k.erase(0, start);
    return k;
}

std::vector<std::string> build_help_files(const std::string& input) {
    std::ifstream in(input);
    size_t size_f = file_size(input);
    size_t size_ch = size_f / 10;
    //std::cout << "Размер файла: " << size_f / 1024 / 1024 << " MB\n";
    //std::cout << "Размер чанка: " << size_ch / 1024 / 1024 << " MB\n";
    std::vector<std::string> files;
    std::string line;
    std::ofstream out;
    size_t size = 0;
    int id = 0;
    auto open_new = [&]() {
        if (out.is_open())
            out.close();
        std::string name = "help" + std::to_string(id++) + ".txt";
        files.push_back(name);
        out.open(name);
        size = 0;
    };
    open_new();
    while (std::getline(in, line)) {
        if (size + line.size() + 1 > size_ch) {
            open_new();
        }
        out << line << '\n';
        size += line.size() + 1;
    }
    out.close();
    return files;
}

struct Row {
    std::string line;
    std::string key;
};

void sort_help_file(const std::string& file, const SortConfig& cfg) {
    std::ifstream in(file);
    if (!in.is_open())
        return;

    std::vector<Row> data;
    std::string line;

    while (std::getline(in, line)) {
        data.push_back({ line, key(line, cfg) });
    }

    in.close();

    std::sort(data.begin(), data.end(),[&](const Row& a, const Row& b) {
            const std::string& ka = a.key;
            const std::string& kb = b.key;

            if (cfg.column == 0 || cfg.column == 3) {
                try {
                    if (cfg.column == 0) {
                        long long na = std::stoll(ka);
                        long long nb = std::stoll(kb);

                        if (cfg.desc) {
                            return na > nb;
                        } else {
                            return na < nb;
                        }
                    } else {
                        double da = std::stod(ka);
                        double db = std::stod(kb);

                        if (cfg.desc) {
                            return da > db;
                        } else {
                            return da < db;
                        }
                    }
                }
                catch (const std::exception&) {
                    if (cfg.desc) {
                        return ka > kb;
                    } else {
                        return ka < kb;
                    }
                }
            }

            if (cfg.desc) {
                return ka > kb;
            } else {
                return ka < kb;
            }
        });

    std::ofstream out(file, std::ios::trunc);

    for (const auto& row : data) {
        out << row.line << '\n';
    }

    out.close();
}

void sort_all_help(std::vector<std::string>& files,const SortConfig& cfg) {
    for (auto& f : files) {
        sort_help_file(f, cfg);
    }
}

struct Node {
    std::string key;
    std::string line;
    int idx;
    long long order;
};

struct Cmp {
    bool desc;
    int column;
    bool operator()(const Node& a, const Node& b) const {
        if (a.key == b.key)
            return false;
        if (column == 0 || column == 3) {
            try {
                if (column == 0) {
                    long long na = std::stoll(a.key);
                    long long nb = std::stoll(b.key);
                    if (desc) {
                        return na < nb;
                    } else {
                        return na > nb;
                    }
                } else {
                    double na = std::stod(a.key);
                    double nb = std::stod(b.key);
                    if (desc) {
                        return na < nb;
                    } else {
                        return na > nb;
                    }
                }
            } catch (const std::exception&) {
                if (desc) {
                    return a.key < b.key;
                } else {
                    return a.key > b.key;
                }
            }
        }
        if (desc) {
            return a.key < b.key;
        } else {
            return a.key > b.key;
        }
    }
};

long long GLOBAL_ORDER = 0;

void merge(
    const std::vector<std::string>& files,
    const std::string& outFile,
    const SortConfig& cfg
) {
    std::vector<std::ifstream> in(files.size());
    for (int i = 0; i < (int)files.size(); i++)
        in[i].open(files[i]);
        
    std::ofstream out(outFile);
    std::priority_queue<Node,std::vector<Node>,Cmp> heap((Cmp{cfg.desc, cfg.column}));
    std::string line;
    for (int i = 0; i < (int)files.size(); i++) {
        if (std::getline(in[i], line)) {
            heap.push({ key(line, cfg), line, i, GLOBAL_ORDER++ });
        }
    }
    while (!heap.empty()) {
        auto cur = heap.top();
        heap.pop();
        out << cur.line << '\n';
        if (std::getline(in[cur.idx], line)) {
            heap.push({ key(line, cfg), line, cur.idx, GLOBAL_ORDER++ });
        }
    }
    for (auto& f : in)
        f.close();
    for (auto& f : files)
        fs::remove(f);
}

void __cdecl sort_file(const char* input, const char* output, int key) {
    std::ifstream header_in(input);
    std::string header;
    std::getline(header_in, header);
    header_in.close();

    auto files = build_help_files(input);
    SortConfig cfg;
    cfg.desc = key < 0;
    cfg.column = abs(key) - 1;
    sort_all_help(files, cfg);
    merge(files, output, cfg);

    std::ifstream sorted_in(output);
    std::ofstream final_out("temp_sorted.txt");
    final_out << header << '\n';
    std::string line;
    bool first = true;
    while (std::getline(sorted_in, line)) {
        if (first) {
            first = false;
            if (line == header)
                continue;
        }
        final_out << line << '\n';
    }

    sorted_in.close();
    final_out.close();
    fs::remove(output);
    fs::rename("temp_sorted.txt", output);
}