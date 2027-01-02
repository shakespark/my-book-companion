/* plugin_api.h：核心和插件之间唯一的约定，只用 C 的类型 */
#ifndef PLUGIN_API_H
#define PLUGIN_API_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define PLUGIN_ABI 1

typedef struct plugin_ctx plugin_ctx;   /* 不透明：核心看不到里面 */

typedef struct plugin_api {
    uint32_t abi;            /* 填 PLUGIN_ABI，核心先核对再用 */
    uint32_t size;           /* 填 sizeof(plugin_api)，以后只在末尾加成员 */
    const char *name;
    plugin_ctx *(*create)(const char *config);
    /* 返回写入 out 的字节数，负数是错误码。out 由调用方分配和释放 */
    int  (*process)(plugin_ctx *, const uint8_t *in, size_t n, uint8_t *out, size_t cap);
    void (*destroy)(plugin_ctx *);   /* 谁 create，就由谁的 destroy 释放 */
} plugin_api;

/* 每个插件只导出这一个符号 */
const plugin_api *plugin_entry(void);
#ifdef __cplusplus
}
#endif
#endif
