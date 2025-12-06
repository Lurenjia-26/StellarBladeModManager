import threading
from .model import ModManagerModel
from .view import AppView


class AppController:
    def __init__(self):
        self.model = ModManagerModel()
        self.view = AppView(self)

        # 仅在游戏路径或安装路径未设置时才尝试自动扫描
        if not self.model.get_game_path() or not self.model.get_install_path():
            self.view.update_status("正在尝试自动扫描游戏路径...")

            if self.model.auto_scan_steam():
                self.view.show_message("自动扫描成功", "已找到 Stellar Blade 路径，并自动设置 Mod 安装目标路径。",
                                       is_error=False)

        # 初始刷新
        self.refresh_view()

    def run(self):
        self.view.mainloop()

    def refresh_view(self):
        """从模型获取最新数据并刷新视图"""
        mods = self.model.get_mod_list()
        self.view.show_mod_list(mods)

        # 界面左下角显示当前指向的安装路径
        install_p = self.model.get_install_path()
        if not install_p:
            self.view.update_status("警告: 安装路径未设置")
        else:
            # 检查安装目录是否存在
            if not install_p.exists():
                self.view.update_status("⚠️ 安装路径不存在，请检查设置。")
            else:
                # 只显示关键路径部分，例如 Paks/~mods
                display_path = ".../" + "/".join(install_p.parts[-3:])
                self.view.update_status(f"目标安装路径:\n{display_path}")

    # --- 事件处理 (保持不变) ---

    def on_import_click(self):
        # 只要 Mod 库路径存在就可以导入，不强制要求 Install Path 存在
        file_path = self.view.ask_file()
        if file_path:
            self.view.update_status("正在导入...")
            threading.Thread(target=self._import_thread, args=(file_path,)).start()

    def _import_thread(self, file_path):
        def callback(success, msg):
            self.view.after(0, lambda: self._finish_import(success, msg))

        self.model.import_mod_zip(file_path, callback)

    def _finish_import(self, success, msg):
        if success:
            self.refresh_view()
            self.view.update_status("导入完成")
        else:
            self.view.show_message("导入失败", msg, is_error=True)
            self.view.update_status("出错")

    def on_toggle_mod(self, mod_name):
        try:
            install_path = self.model.get_install_path()
            if not install_path:
                raise FileNotFoundError("请先在设置中配置 Mod 安装目标路径")

            target = install_path / mod_name
            enable = not target.exists()

            self.model.toggle_mod(mod_name, enable)
            self.view.update_status(f"{'启用' if enable else '禁用'} {mod_name}")

        except Exception as e:
            self.view.show_message("错误", str(e), is_error=True)
            self.refresh_view()

    def on_settings_click(self):
        self.view.open_settings_dialog(
            str(self.model.get_game_path() or ""),
            str(self.model.get_library_path()),
            str(self.model.get_install_path() or ""),
            self.on_save_settings
        )

    def on_save_settings(self, game_path, lib_path, install_path):
        self.model.set_paths(game_path, lib_path, install_path)
        self.refresh_view()
        self.view.show_message("成功", "设置已保存")
