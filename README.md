# 食运降临 · 官方餐品

这里制作 77 道餐品：「食运家常」66 道、「饮品与汤」7 道、「西餐」4 道。一次制作得到三个可离线导入的 `.sypack`。本仓只需要公开制作套件，不需要应用源码、Android SDK、Gradle 或联网。

[餐品目录](art/pack/catalog.json) · [实拍与制作原件](tools/breakfast/README.md) · [手机出厂标准](docs/base-pack.md) · [协作约定](AGENTS.md)

## 从原件做出三包

1. 准备 [sdk.lock.json](sdk.lock.json) 中的原版 ZIP。可把它放在本仓 `sdk/` 目录，或通过下方参数传入。程序先验证文件和版本，再解压到本次构建的临时目录。不要把套件源码复制进本仓。
2. 使用 Python 3.13，按 ZIP 中 `tools/art/requirements-sdk.txt` 安装制作依赖（含 NumPy、Pillow、Numba）。准备 Blender 5.3.1、JDK 17、Kotlin/JVM 编译器与中文楷体。默认用 PATH 中的 `blender`、`java`、`kotlinc` 和 Windows `simkai.ttf`。也可指定 `BLENDER`、`JAVA_HOME`、`KOTLINC`、`SHIYUN_CALLIGRAPHY`；设置 `KOTLIN_HOME` 时优先使用该发行版的 `lib` 目录。
3. 在仓库根目录运行（以下为 PowerShell）：

~~~powershell
New-Item -ItemType Directory -Force build/logs | Out-Null
python -B -u build.py --sdk ./sdk/shiyun-pack-kit-1.0.0.zip *> build/logs/food.log
$code = $LASTEXITCODE
Add-Content build/logs/food.log "EXIT=$code"
Get-Content build/logs/food.log -Tail 12
~~~

只有退出码为 0 才取用 `build/release/`。构建先检查原件、接触关系和真实网格，再压缩、复核画质、写入题字和预览，最后验包。失败保留上一次完整成品。快速核对身份、精选及失败恢复用 `python -B test_build.py`。

## 交给家人或应用

- **家人**：单独转发 `base.sypack`、`drinks-soups.sypack` 或 `western.sypack` 即可。升级旧版单包时先补饮品与汤，再换基础包。手机从本机导入，不用解压；原菜单和已装餐品断网重开仍能抽取。
- **应用维护者**：交付整个 `build/release/` 目录，含三包、`catalog.json`、`catalog.csv`、`plates.json` 和 `bowl.json`。`legacy/` 是独立审片所需的旧食器，不进家庭版。应用使用自己的锁确认输入，不能把餐品仓当作相邻源码直接导入。
- **制作者**：应用仓维护通用 SDK，本仓维护配方和餐品身份。更新套件时，先核对受信任的原始交付件，再一起更新锁中的文件名、版本和摘要。不要通过跳过校验接收同名文件。

[主题与精选](catalog/selection.json)是浏览和首装设计，不改变当前三包的交付。旧版 48 道的模型键与餐品 ID 对应关系见[历史目录](catalog/history/base-1.2.0.json)。
