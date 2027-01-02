# 老 C/C++ 系统改造手册

一页的工作手册，不是整本书的导读。取材 Fundamentals of Software Architecture 第二版（Mark Richards、Neal Ford，O'Reilly 2025，Calibre id 6914），C/C++ 和迁移的做法大多是本站补的。

- 网址 https://t.miaowuao.cn/legacy/ ，键前缀 `lg-`。
- 读者：正在改造一个老 C/C++ 系统的人，边看边填。系统的具体情况不写进页面，也不写进仓库（仓库是公开的）。
- `index.html` 是生成的，不手改。改 `tools/page.src.html`（页面）或 `tools/code/`（页面上给人复制的脚本和样板），再跑 `python3 tools/build.py`。短命令写在 `build.py` 里。
- 每条标「书＋章号」或「补充」，改内容时别混。
- 填的内容只存在浏览器里。**没有加进跨设备同步的白名单，页面也不加载 `/_home/sync.js`**，页头写了「不会上传」；要接同步，先问用户，再改那句话。
- `lg-done-<步骤>`：一步的勾全打上就写 1，首页卡片靠它算进度，共 7 步。
- 检查：`node tools/check.mjs index.html`。改了 `tools/code/` 里的脚本，要拿小样例真跑一遍。

进度和待办在 `NEXT_STEPS.md`。
