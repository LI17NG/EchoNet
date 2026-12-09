# EchoNet

EchoNet 是一个 Python 课程设计项目，用来分析有向好友提名网络，并观察信息如何在网络中逐轮扩散。

## 网页版

在仓库根目录运行以下命令。建议使用 Python 3.11。

```powershell
python -m pip install -r EchoNet/support/requirements.txt
cd EchoNet/support
python -m streamlit run ../app.py --server.address 127.0.0.1
```

打开终端显示的本地地址。Windows 上也可以在安装依赖后双击 `EchoNet/support/Launch_EchoNet.bat`。

可在「数据管理」使用自带的模拟工作簿，或导入自己的 XLSX。工作簿需要有一列姓名，以及一列或多列好友姓名。关系方向为**提名者 → 被提名者**。在「信息传播」选定起点和采纳门槛后，可以回放每一轮的变化。达到门槛的节点在该轮结束时一起加入，下一轮才影响其他节点。

## 命令行版

```powershell
python EchoNet_CLI/main.py
```

命令行版自带 `demo.csv`，无需安装第三方包。可查询沿提名方向的最短路径，也可查看按层扩散的过程。需要使用自己的 CSV 时，运行 `python EchoNet_CLI/main.py 路径.csv`。CSV 须以 UTF-8 编码保存，首行是表头，首列是姓名，其余列是好友姓名。每位好友也应出现在首列名单中。

## 代码与数据

| 路径 | 用途 |
| --- | --- |
| `EchoNet/app.py` | 网页入口、传播模拟与实验管理 |
| `EchoNet/data.py` | Excel 导入与姓名匹配 |
| `EchoNet/core.py` | 网络分析与传播计算 |
| `EchoNet/views.py` | 图表和交互视图 |
| `EchoNet_CLI/main.py` | 命令行分析工具 |

仓库示例均为模拟数据。课程原始名单和本地实验数据库留在本机。
