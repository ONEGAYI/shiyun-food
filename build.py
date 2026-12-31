"""从本仓原件和已锁定的 SDK 离线重建官方餐品；失败不替换上一次成品。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
RECIPES = ROOT / "tools/breakfast"
CATALOG = ROOT / "art/pack/catalog.json"
LOCK = json.loads((ROOT / "sdk.lock.json").read_text(encoding="utf-8"))


def unpack_sdk(package: Path, dest: Path):
    if not package.is_file():
        raise ValueError(f"缺少 {package}，请用 --sdk 指定 {LOCK['file']}，无需应用源码")
    with package.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != LOCK["sha256"]:
            raise ValueError("制作套件校验不符；请使用 sdk.lock.json 对应的原始 ZIP")
        with zipfile.ZipFile(src) as archive:
            if archive.read("SDK_VERSION").decode().strip() != LOCK["version"]:
                raise ValueError("制作套件版本不符")
            archive.extractall(dest)


def publish(staged: Path, output: Path):
    """公开成品在最终父目录下创建；不把私有暂存目录的访问权限带给接收方。"""
    if not staged.is_dir():
        raise FileNotFoundError(staged)
    if output.is_symlink() or output.is_junction() or (output.exists() and not output.is_dir()):
        raise ValueError(f"交付目标不是普通目录：{output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    batch = uuid.uuid4().hex
    ready = output.parent / (".ready-" + batch)
    # 若切换和回滚都被占用，唯一的旧版不能随私有暂存目录销毁。
    previous = output.parent / (".previous-" + batch)
    ready.mkdir()
    try:
        for path in staged.rglob("*"):
            if path.is_symlink() or path.is_junction():
                raise ValueError(f"不能交付链接：{path}")
            dest = ready / path.relative_to(staged)
            if path.is_dir():
                dest.mkdir(exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with path.open("rb") as src, dest.open("xb") as new:
                    shutil.copyfileobj(src, new)
        backup = output.exists()
        if backup:
            output.rename(previous)
        try:
            ready.rename(output)
        except OSError:
            if backup:
                try:
                    previous.rename(output)
                except OSError as error:
                    raise OSError(f"无法回滚，原成品仍在 {previous}") from error
            raise
        if backup:
            shutil.rmtree(previous)
    finally:
        if ready.exists():
            shutil.rmtree(ready)


def compiler_args(env, java):
    """Windows 下 subprocess 不补 .bat；先按 PATH 和 PATHEXT 找到实际启动器。"""
    if env.get("KOTLIN_HOME"):
        home = Path(env["KOTLIN_HOME"]).resolve()
    else:
        name = env.get("KOTLINC") or "kotlinc"
        launcher = shutil.which(name, path=env.get("PATH"))
        if not launcher:
            raise ValueError(f"找不到 {name}；请设置 KOTLINC 或 KOTLIN_HOME")
        path = Path(launcher).resolve()
        home = path.parent.parent
        # 有完整发行版时直调编译器，避免批处理入口在带空格的目录中丢失自身路径。
        if path.suffix.lower() != ".bat" or not (home / "lib/kotlin-compiler.jar").is_file():
            return [str(path)]
    return [java, f"-Dkotlin.home={home}", "-cp", home / "lib/*",
            "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler"]


def prepare(temp, package, imported=None):
    sdk = temp / "sdk"
    unpack_sdk(package, sdk)
    paths = [sdk / "tools/pack", sdk / "tools/breakfast", RECIPES, ROOT]
    sys.path[:0] = [str(p) for p in paths]
    native, actors = temp / "native", temp / "actors"
    actors.mkdir()
    env = dict(os.environ, SHIYUN_SDK_ROOT=str(sdk), SHIYUN_NATIVE_SHAPES=str(native),
               PYTHONPATH=os.pathsep.join(map(str, paths)), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    python = [sys.executable, "-B"]
    blender = [env.get("BLENDER", "blender"), "-b", "--factory-startup", "--disable-autoexec",
               "-noaudio", "-t", "8", "--python-exit-code", "1", "-P"]

    def run(*args):
        print("+", *(str(a) for a in args), flush=True)
        subprocess.run(args, cwd=ROOT, env=env, check=True)

    if imported:
        native = imported / "exports/breakfast"
        actors = imported / "generated/shiyun/assets/stage/acting"
        env["SHIYUN_NATIVE_SHAPES"] = str(native)
        return native, actors, python, blender, env, run

    # 仅这两盘沿用早期 Kotlin 造型。没有 Android 插件、模拟器或 Gradle 工程。
    jar = temp / "shapes.jar"
    java = Path(env["JAVA_HOME"]) / "bin/java" if env.get("JAVA_HOME") else "java"
    compiler = compiler_args(env, java)
    run(*compiler, ROOT / "native/DishMesh.kt", "-include-runtime", "-d", jar)
    run(java, "-Dfile.encoding=UTF-8", "-cp", jar, ROOT / "native/WritePlates.java", native)

    import numpy as np
    from shape_glb import write_shape
    from template_shapes import plate, egg

    profile = json.loads((ROOT / "art/egg.json").read_text(encoding="utf-8"))["profile"]
    write_shape(actors / "plate.glb", *plate())
    write_shape(actors / "egg.glb", *egg(np.array(profile)))
    return native, actors, python, blender, env, run


def make(temp, sdk, stills=None, samples=28, imported=None):
    native, actors, python, blender, env, run = prepare(temp, sdk, imported)
    if stills is not None:
        if stills.exists():
            raise ValueError(f"请指定新目录：{stills}")
        run(*python, "-m", "unittest", "test_feast", "-v")
        run(*blender, RECIPES / "feast_plates.py", "--", stills, native, actors, "--samples", str(samples))
        run(*python, RECIPES / "check_feast.py", stills, "--write-bounds")
        return

    from lettering import render_labels
    from catalog_stills import render
    from mobile_trays import run as compress
    from tray_mesh import finish_trays

    stage = temp / "release"
    legacy = stage / "legacy"
    trays = legacy / "feast-trays/assets/feast/mesh"
    signs = legacy / "feast-signs/assets"
    dinner = legacy / "dinner-bowl/assets"
    bowl = dinner / "feast/mesh"
    # 先检查制作输入，再检查压缩后真正交付的文件。
    run(*python, "-m", "unittest", "-v", "test_build")
    run(*python, "-m", "unittest", "discover", "-s", RECIPES, "-v")
    run(*blender, RECIPES / "tray_mesh.py", "--", trays, native, actors)
    finish_trays(trays, stage / "plates.json")
    run(*python, RECIPES / "test_tray_mesh.py", trays)
    run(*blender, "tools/fold/tray.py", "--", bowl)
    compress(bowl, stage / "bowl.json")
    for test in ("test_tray", "test_rice_real"):
        run(*blender, f"tools/fold/{test}.py", "--", bowl)
    render(bowl, dinner / "feast/catalog")
    labels = {r["model"]: r["name"] for r in json.loads(CATALOG.read_text(encoding="utf-8"))["foods"]}
    render_labels(dinner, {"braise": labels.pop("braise")})
    render_labels(signs, labels)
    run(*python, "tools/pack/base.py", legacy, stage / "base.sypack", stage / "catalog.csv")
    env.update(SHIYUN_BAKED=str(legacy), SHIYUN_BASE_PACK=str(stage / "base.sypack"),
               SHIYUN_DRINKS_SOUPS_PACK=str(stage / "drinks-soups.sypack"),
               SHIYUN_WESTERN_PACK=str(stage / "western.sypack"))
    run(*python, "-m", "unittest", "discover", "-s", "tools/pack", "-v")
    shutil.copyfile(CATALOG, stage / "catalog.json")
    publish(stage, BUILD / "release")
    print("成品目录：", BUILD / "release")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=ROOT / "sdk" / LOCK["file"])
    parser.add_argument("--stills", type=Path, help="只生成 V19 七视角棚拍，写入新的输出目录")
    parser.add_argument("--samples", type=int, default=28)
    parser.add_argument("--mesh-build", type=Path, help="棚拍可用已有的历史网格目录")
    args = parser.parse_args()
    if args.mesh_build and not args.stills:
        parser.error("--mesh-build 只用于 --stills")
    if not 1 <= args.samples <= 4096:
        parser.error("采样数须在 1–4096")
    BUILD.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as directory:
        try:
            make(Path(directory), args.sdk, args.stills and args.stills.resolve(),
                 args.samples, args.mesh_build and args.mesh_build.resolve())
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            parser.error(str(error))


if __name__ == "__main__":
    main()
