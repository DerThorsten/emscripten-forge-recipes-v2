#include <rapidjson/document.h>
#include <rapidjson/stringbuffer.h>
#include <rapidjson/writer.h>
#include <cstdio>
#include <cstring>

int main() {
    rapidjson::Document d;
    d.Parse("{\"a\": [1, 2, 3], \"name\": \"wasm\", \"x\": 1.5}");
    if (d.HasParseError() || !d["a"].IsArray() || d["a"].Size() != 3 ||
        d["a"][2].GetInt() != 3 || std::strcmp(d["name"].GetString(), "wasm") != 0 ||
        d["x"].GetDouble() != 1.5) {
        std::printf("parse failed\n");
        return 1;
    }
    d["a"].PushBack(4, d.GetAllocator());
    rapidjson::StringBuffer sb;
    rapidjson::Writer<rapidjson::StringBuffer> w(sb);
    d["a"].Accept(w);
    if (std::strcmp(sb.GetString(), "[1,2,3,4]") != 0) {
        std::printf("wrong output: %s\n", sb.GetString());
        return 1;
    }
    std::printf("rapidjson ok\n");
    return 0;
}
