import customtkinter as ctk
from tkinter import filedialog, messagebox


class SettingsWindow(ctk.CTkToplevel):
    """独立的设置弹窗"""

    def __init__(self, parent, current_game, current_lib, current_install, on_save):
        super().__init__(parent)
        self.title("设置")
        self.geometry("600x450")  # 加高一点
        self.resizable(False, False)
        self.on_save = on_save

        # 1. 游戏根目录
        ctk.CTkLabel(self, text="游戏根目录: ").pack(pady=(15, 0), padx=20, anchor="w")
        self.entry_game = ctk.CTkEntry(self, width=450)
        self.entry_game.insert(0, current_game)
        self.entry_game.pack(pady=5, padx=20, anchor="w")
        ctk.CTkButton(self, text="浏览", width=60, command=self.browse_game).place(x=500, y=40)

        # 2. Mod 库路径
        ctk.CTkLabel(self, text="Mod 库存储路径").pack(pady=(15, 0), padx=20, anchor="w")
        self.entry_lib = ctk.CTkEntry(self, width=450)
        self.entry_lib.insert(0, current_lib)
        self.entry_lib.pack(pady=5, padx=20, anchor="w")
        ctk.CTkButton(self, text="浏览", width=60, command=self.browse_lib).place(x=500, y=115)

        # 3. Mod 安装目标路径 (重要)
        ctk.CTkLabel(self, text="Mod 安装目标路径").pack(pady=(15, 0), padx=20, anchor="w")
        self.entry_install = ctk.CTkEntry(self, width=450, placeholder_text="游戏读取 Mod 的实际文件夹")
        self.entry_install.insert(0, current_install)
        self.entry_install.pack(pady=5, padx=20, anchor="w")
        ctk.CTkButton(self, text="浏览", width=60, command=self.browse_install).place(x=500, y=190)

        # 提示文字
        ctk.CTkLabel(self, text="注意：启用 Mod 时，文件会被复制到‘安装目标路径’中。",
                     text_color="gray", font=("Arial", 12)).pack(pady=10)

        # 保存按钮
        ctk.CTkButton(self, text="保存设置", command=self.save_action, height=40).pack(side="bottom", pady=20)

        self.attributes("-topmost", True)

    def browse_game(self):
        p = filedialog.askdirectory()
        if p:
            self.entry_game.delete(0, 'end')
            self.entry_game.insert(0, p)

    def browse_lib(self):
        p = filedialog.askdirectory()
        if p:
            self.entry_lib.delete(0, 'end')
            self.entry_lib.insert(0, p)

    def browse_install(self):
        p = filedialog.askdirectory(title="选择游戏的 ~mods 文件夹")
        if p:
            self.entry_install.delete(0, 'end')
            self.entry_install.insert(0, p)

    def save_action(self):
        self.on_save(
            self.entry_game.get(),
            self.entry_lib.get(),
            self.entry_install.get()
        )
        self.destroy()


class AppView(ctk.CTk):
    # ... (AppView 的其他代码保持不变，除了 open_settings_dialog) ...
    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        self.title("Stellar Blade Mod Manager")
        self.geometry("900x600")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        self._setup_ui()

    def _setup_ui(self):
        # 保持之前的代码不变
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.logo = ctk.CTkLabel(self.sidebar, text="SB MOD MANAGER", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo.grid(row=0, column=0, padx=20, pady=(20, 20))

        self.btn_import = ctk.CTkButton(self.sidebar, text="导入 Mod", command=self.controller.on_import_click)
        self.btn_import.grid(row=1, column=0, padx=20, pady=10)

        self.btn_settings = ctk.CTkButton(self.sidebar, text="设置", fg_color="transparent", border_width=2,
                                          text_color=("gray10", "#DCE4EE"), command=self.controller.on_settings_click)
        self.btn_settings.grid(row=2, column=0, padx=20, pady=10)

        self.lbl_status = ctk.CTkLabel(self.sidebar, text="就绪", text_color="gray", wraplength=180)
        self.lbl_status.grid(row=3, column=0, padx=20, pady=20, sticky="s")
        self.sidebar.grid_rowconfigure(3, weight=1)

        self.main_area = ctk.CTkScrollableFrame(self, label_text="Mod 列表")
        self.main_area.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

    def show_mod_list(self, mods_data):
        for widget in self.main_area.winfo_children():
            widget.destroy()
        if not mods_data:
            ctk.CTkLabel(self.main_area, text="暂无 Mod，请先导入或检查设置").pack(pady=20)
            return
        for mod in mods_data:
            self._create_mod_row(mod)

    def _create_mod_row(self, mod_data):
        row = ctk.CTkFrame(self.main_area)
        row.pack(fill="x", pady=5)
        name_lbl = ctk.CTkLabel(row, text=mod_data["name"], font=ctk.CTkFont(size=14))
        name_lbl.pack(side="left", padx=15, pady=10)
        switch = ctk.CTkSwitch(row, text="启用", command=lambda m=mod_data["name"]: self.controller.on_toggle_mod(m))
        switch.pack(side="right", padx=15)
        if mod_data["enabled"]:
            switch.select()
        else:
            switch.deselect()

    def update_status(self, text):
        self.lbl_status.configure(text=text)

    def show_message(self, title, msg, is_error=False):
        if is_error:
            messagebox.showerror(title, msg)
        else:
            messagebox.showinfo(title, msg)

    def ask_file(self):
        return filedialog.askopenfilename(filetypes=[("压缩文件", "*.zip *.7z")])

    # 修改传递参数
    def open_settings_dialog(self, current_game, current_lib, current_install, save_callback):
        SettingsWindow(self, current_game, current_lib, current_install, save_callback)
