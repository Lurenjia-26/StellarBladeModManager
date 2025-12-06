import os
import shutil
import json
import zipfile
import py7zr
from pathlib import Path


class ModManagerModel:
    def __init__(self):
        self.config_file = Path(os.getcwd()) / "config.json"
        self.config = {
            "game_path": "",
            "library_path": str(Path(os.getcwd()) / "ModLibrary"),
            "install_path": ""  # Mod 安装的目标文件夹
        }
        self.load_config()

    # --- 配置管理 ---
    def load_config(self):
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    saved = json.load(f)
                    # 确保旧配置加载时不会丢失新的 install_path 键
                    self.config.update(saved)
            except Exception:
                pass
        Path(self.config["library_path"]).mkdir(parents=True, exist_ok=True)

    def save_config(self):
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
        Path(self.config["library_path"]).mkdir(parents=True, exist_ok=True)

    def get_game_path(self):
        return Path(self.config["game_path"]) if self.config["game_path"] else None

    def get_library_path(self):
        return Path(self.config["library_path"])

    def get_install_path(self):
        if self.config["install_path"]:
            return Path(self.config["install_path"])

        return None  # 如果没有配置，返回 None

    def set_paths(self, game_path, lib_path, install_path):
        self.config["game_path"] = game_path
        self.config["library_path"] = lib_path
        self.config["install_path"] = install_path
        self.save_config()

    # --- 自动扫描功能 (新增) ---
    def auto_scan_steam(self):
        """扫描常见的 Steam 库路径，寻找 StellarBlade 游戏文件夹，并设置默认 Mod 目标路径。"""
        common_paths = [
            Path("C:/Program Files (x86)/Steam/steamapps/common"),
            Path("D:/SteamLibrary/steamapps/common"),
            Path("E:/SteamLibrary/steamapps/common"),
        ]

        target_folder = "StellarBlade"
        # 默认 Mod 安装路径
        default_mod_subpath = Path("SB/Content/Paks/~mods")

        found = False
        for common_root in common_paths:
            potential_game_path = common_root / target_folder
            # 简单检查是否为正确的游戏目录结构
            if potential_game_path.exists() and (potential_game_path / "SB").exists():
                # 1. 设置游戏根目录
                self.config["game_path"] = str(potential_game_path)

                # 2. 设置 Mod 安装目标路径为默认路径
                potential_install_path = potential_game_path / default_mod_subpath
                self.config["install_path"] = str(potential_install_path)

                self.save_config()
                found = True
                break

        return found

    # --- 导入外部 Mod 的辅助方法 ---
    def _import_external_mod(self, mod_name, src_path, dst_path):
        """将 Mod 从游戏安装路径 (src) 复制到 Mod 库 (dst)。"""
        try:
            # 使用 copytree 复制整个 Mod 文件夹
            shutil.copytree(src_path, dst_path)
            print(f"自动导入外部 Mod 成功: {mod_name}")
            return True
        except Exception as e:
            # 如果复制失败，通常是权限或文件损坏问题
            print(f"自动导入外部 Mod 失败 ({mod_name}): {e}")
            return False

    # --- 业务逻辑 (核心同步功能) ---
    def get_mod_list(self):
        """
        读取并同步 Mod 列表。
        规则：
        1. 仅在库中：显示禁用。
        2. 两边都有：显示启用。
        3. 仅在游戏目录中：自动导入到库中，然后显示启用。
        """
        lib_path = self.get_library_path()
        install_path = self.get_install_path()

        # 1. 收集所有 Mod 名称 (Library + Install)
        all_mod_names = set()
        if lib_path.exists():
            all_mod_names.update(d.name for d in lib_path.iterdir() if d.is_dir())

        game_mods_in_install = {}
        if install_path and install_path.exists():
            for d in install_path.iterdir():
                if d.is_dir():
                    game_mods_in_install[d.name] = d  # 存储 Path 对象
                    all_mod_names.add(d.name)

        mods = []

        for mod_name in sorted(list(all_mod_names)):
            in_library = (lib_path / mod_name).exists()
            in_install = mod_name in game_mods_in_install

            is_enabled = False

            if in_install and not in_library:
                # 规则 3: 仅在游戏目录中 -> 自动导入到库
                lib_dst = lib_path / mod_name
                install_src = game_mods_in_install[mod_name]

                # 执行导入操作
                if self._import_external_mod(mod_name, install_src, lib_dst):
                    in_library = True  # 导入成功，现在 Mod 库中也有了
                    is_enabled = True  # 并且显示启用
                else:
                    # 导入失败，仍然显示启用 (因为它在游戏文件夹里)
                    # 此时用户将无法禁用，直到手动解决文件问题
                    is_enabled = True

            elif in_install and in_library:
                # 规则 2: 两边都有 -> 启用
                is_enabled = True

            elif in_library and not in_install:
                # 规则 1: 仅在库中 -> 禁用
                is_enabled = False

            # 只有在 Mod 库中存在的 Mod (包括自动导入的) 才会在列表中显示和管理
            if in_library:
                mods.append({"name": mod_name, "enabled": is_enabled})

        return mods

    def toggle_mod(self, mod_name, enable):
        lib_path = self.get_library_path()
        install_path = self.get_install_path()

        if not install_path:
            raise FileNotFoundError("Mod 安装目录未设置，请在设置中配置")

        src = lib_path / mod_name
        dst = install_path / mod_name

        if enable:
            install_path.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                shutil.copytree(src, dst)
        else:
            if dst.exists():
                if dst.is_dir():
                    shutil.rmtree(dst)
                else:
                    os.remove(dst)

    def import_mod_zip(self, file_path, callback=None):
        """解压并智能处理"""
        try:
            file_path = Path(file_path)
            mod_name = file_path.stem
            lib_path = self.get_library_path()

            # 确保 Mod 库路径存在
            lib_path.mkdir(parents=True, exist_ok=True)

            extract_to = lib_path / mod_name

            if extract_to.exists():
                import time
                extract_to = lib_path / f"{mod_name}_{int(time.time())}"

            extract_to.mkdir(parents=True, exist_ok=True)

            # 解压
            if file_path.suffix.lower() == '.zip':
                with zipfile.ZipFile(file_path, 'r') as z:
                    z.extractall(extract_to)
            elif file_path.suffix.lower() == '.7z':
                with py7zr.SevenZipFile(file_path, mode='r') as z:
                    z.extractall(path=extract_to)

            # 智能去壳
            items = list(extract_to.iterdir())
            visible_items = [i for i in items if not i.name.startswith('.')]

            if len(visible_items) == 1 and visible_items[0].is_dir():
                single_folder = visible_items[0]
                for sub in single_folder.iterdir():
                    shutil.move(str(sub), str(extract_to))
                single_folder.rmdir()

            if callback:
                callback(True, f"导入成功: {mod_name}")
        except Exception as e:
            if callback:
                callback(False, str(e))
