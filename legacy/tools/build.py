"""把 page.src.html 和 code/ 里的脚本拼成 ../index.html。改页面改这两处，不手改 index.html。"""
import json,sys,os
b=os.path.dirname(os.path.abspath(__file__)); r=lambda n:open(f'{b}/code/{n}',encoding='utf-8').read()
C=dict(arch=r('arch_check.py'),golden=r('golden.sh'),plugin=r('plugin_api.h'),sw=r('switch.cpp'),
deps='''# 单个文件：列出它用到的所有非系统头文件（-I 换成你的）
g++ -MM -I include src/foo.cpp

# CMake 项目：画出库和程序之间的依赖
cmake --graphviz=deps.dot -S . -B build && dot -Tsvg deps.dot -o deps.svg''',
globals='''# 可写的全局变量和静态变量，一个都别漏
find build -name '*.o' -exec nm -A -C --defined-only {} + | grep -E ' [BDbd] '

# 最大的 20 个函数（第二列是字节数，十六进制）
find build -name '*.o' -exec nm -C -S --size-sort --defined-only {} + | grep -i ' t ' | sort -k2 | tail -20''',
hot='''# git
git log --since='1 year ago' --name-only --pretty=format: -- '*.c' '*.cc' '*.cpp' '*.h' '*.hpp' \\
  | grep . | sort | uniq -c | sort -rn | head -30

# svn（日期自己换）
svn log -v -r '{2026-01-01}:HEAD' | grep -E '^ +[AMR] .*\\.(c|cc|cpp|h|hpp)$' \\
  | awk '{print $2}' | sort | uniq -c | sort -rn | head -30

# 复杂度排行（pip install lizard）
lizard -s cyclomatic_complexity src | head -40''',
use='''# 第一次：看看现状，把现有违规记成旧账
python3 arch_check.py arch.rules src --nm build --baseline arch.base --update

# 放进每次构建：只有新增违规才失败
python3 arch_check.py arch.rules src --nm build --baseline arch.base''',
san='''# 内存越界、用了已释放的内存、未定义行为
g++ -g -O1 -fno-omit-frame-pointer -fsanitize=address,undefined ...

# 线程抢数据，要单独编一份，不能和上面混用
g++ -g -O1 -fsanitize=thread ...
# 如果报 unexpected memory mapping，这样运行：
setarch "$(uname -m)" -R ./你的测试程序''',
flags='''# 列出复杂度超过 15 的函数
lizard -C 15 -w src

# 动态库默认不导出任何符号，要导出的单独标 __attribute__((visibility("default")))
# -z defs 让漏掉的依赖在链接时就报错
g++ -fPIC -shared -fvisibility=hidden -Wl,-z,defs ...''')
s=open(f'{b}/page.src.html',encoding='utf-8').read().replace('/*CODE*/',json.dumps(C,ensure_ascii=False).replace('<','\\u003c'))
open(f'{b}/../index.html','w',encoding='utf-8').write(s); print(len(s))
