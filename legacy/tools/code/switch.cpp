// 新旧两份实现藏在同一个接口后面，用配置切换，随时能切回去
#include <cstdio>
#include <memory>
#include <string>

struct Codec {                                   // 接缝：调用方从此只认识它
    virtual ~Codec() = default;
    virtual std::string decode(const std::string& in) = 0;
};

std::string old_decode(const std::string& in) { return in; }   // 原来的函数，一行不改

struct OldCodec : Codec {
    std::string decode(const std::string& in) override { return old_decode(in); }
};
struct NewCodec : Codec {
    std::string decode(const std::string& in) override { return in; }
};
struct ShadowCodec : Codec {                     // 影子模式：返回旧结果，只对比新结果
    OldCodec o; NewCodec n;
    std::string decode(const std::string& in) override {
        std::string a = o.decode(in);
        try {
            if (n.decode(in) != a) std::fprintf(stderr, "codec 不一致，输入 %zu 字节\n", in.size());
        } catch (...) { std::fprintf(stderr, "新 codec 抛了异常\n"); }
        return a;
    }
};
std::unique_ptr<Codec> make_codec(const std::string& mode) {
    if (mode == "new")    return std::unique_ptr<Codec>(new NewCodec);
    if (mode == "shadow") return std::unique_ptr<Codec>(new ShadowCodec);
    return std::unique_ptr<Codec>(new OldCodec);  // 默认走旧的
}
