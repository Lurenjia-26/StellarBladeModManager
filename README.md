# 🚀 Stellar Blade Mod Manager

**Stellar Blade Mod Manager** 是一个使用 Python 和 CustomTkinter 构建的现代化、智能 Mod 管理工具。它旨在简化 Mod 的安装、启用和管理过程，并提供双向同步功能，确保你的 Mod 文件始终有安全备份，并能自动导入手动安装的 Mod。

## ✨ 功能特性

* **智能路径检测**：
    * **自动扫描**常见的 Steam 库路径，查找 `StellarBlade` 游戏根目录。
    * 首次运行时，自动将 **Mod 安装目标路径**配置为虚幻引擎游戏的标准路径：`...\StellarBlade\SB\Content\Paks\~mods`。
* **Mod 库管理**：
    * 在软件目录下维护一个本地 Mod **备份库** (`ModLibrary`)。
    * **导入支持**：可导入 `.zip` 和 `.7z` 格式的压缩文件。
    * **智能解压去壳**：自动检测压缩包内是否包含一层冗余的根文件夹，并自动去除。
* **双向同步与自动导入**：
    * 程序启动时，自动读取并同步本地 Mod 库和游戏安装目录下的文件。
    * **自动导入外部 Mod**：如果 Mod 仅存在于游戏目录下（如手动安装），程序会自动将其**复制导入**到 Mod 库中进行备份，并显示为启用状态。
    * 如果 Mod 仅存在于 Mod 库中，则显示为禁用状态。
* **灵活的路径配置**：允许用户在设置界面中自定义以下三个关键路径：
    * 游戏根目录。
    * Mod 库存储路径。
    * Mod 实际安装的目标路径。
* **一键启用/禁用**：通过界面开关，将 Mod 文件从 Mod 库 **复制** 到游戏安装目录，或从游戏目录 **删除**。

***

## ⚙️ 设计架构与文件结构

本项目采用了 **Model-View-Controller (MVC)** 设计模式，以确保代码的可维护性和模块化 

### 📁 项目结构

```text
StellarModManager/
├── main.py
├── config.json
├── ModLibrary/
│
└── src/
    ├── __init__.py
    ├── model.py
    ├── view.py
    └── controller.py