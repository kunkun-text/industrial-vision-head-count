"""
Halcon 调用封装层

根据实际环境选择调用方式：
  方式1 — Halcon Python 接口 (推荐)
  方式2 — 命令行调用 HDevelop 执行 .hdev 脚本
  方式3 — 占位返回（无 Halcon 环境时用于前端联调）

配置项：
  HALCON_MODE  环境变量，取值 python / cli / mock，默认 mock
  HALCON_ROOT  环境变量，Halcon 安装根目录（cli 模式需要）
"""

import os
import subprocess
import json
import tempfile


class HalconRunner:
    def __init__(self):
        self.mode = os.environ.get("HALCON_MODE", "mock")

    # ──────────────────────────────
    # 对外唯一接口
    # ──────────────────────────────
    def count_heads(self, image_path: str) -> tuple:
        """
        传入图片本地绝对路径，返回 (success: bool, count: int, error: str)
        """
        if not os.path.isfile(image_path):
            return False, 0, f"图片文件不存在: {image_path}"

        if self.mode == "python":
            return self._run_halcon_python(image_path)
        elif self.mode == "cli":
            return self._run_halcon_cli(image_path)
        else:
            return self._run_mock(image_path)

    # ──────────────────────────────
    # 方式1: Halcon Python 接口
    # ──────────────────────────────
    def _run_halcon_python(self, image_path: str) -> tuple:
        """
        通过 Halcon Python 包调用。需要安装：
          pip install halcon
        """
        try:
            import halcon as ha

            image = ha.read_image(image_path)

            # ─── 以下为示例 Halcon 人头检测流程 ───
            # 1. 转灰度
            image_gray = ha.rgb1_to_gray(image)

            # 2. 阈值分割（根据实际场景调整参数）
            regions = ha.threshold(image_gray, 0, 120)

            # 3. 连通域分析
            connected_regions = ha.connection(regions)

            # 4. 根据面积过滤
            selected = ha.select_shape(
                connected_regions, "area", "and", 500, 10000
            )

            # 5. 计数
            count = ha.count_obj(selected)
            # ─── 示例结束 ───

            return True, count, ""

        except Exception as e:
            return False, 0, f"Halcon Python 调用失败: {e}"

    # ──────────────────────────────
    # 方式2: CLI 调用 HDevelop
    # ──────────────────────────────
    def _run_halcon_cli(self, image_path: str) -> tuple:
        """
        通过命令行执行 .hdev 脚本。
        脚本路径: 同目录下的 process.hdev
        """
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            script_path = os.path.join(script_dir, "process.hdev")

            halcon_root = os.environ.get("HALCON_ROOT", "C:/Program Files/MVTec/HALCON-22.05")
            hdevelop_exe = os.path.join(halcon_root, "bin", "x64-win64", "hdevelop.exe")

            # 输出文件：脚本将结果写入此 JSON
            result_file = os.path.join(
                tempfile.gettempdir(), "halcon_result.json"
            )

            cmd = [
                hdevelop_exe,
                "-exec", script_path,
                "-param", f"image_path={image_path}",
                "-param", f"result_file={result_file}",
            ]

            subprocess.run(cmd, check=True, timeout=120)

            if os.path.isfile(result_file):
                with open(result_file, "r") as f:
                    data = json.load(f)
                return True, data.get("count", 0), ""

            return False, 0, "Halcon 未输出结果文件"

        except subprocess.TimeoutExpired:
            return False, 0, "Halcon 处理超时 (120s)"
        except Exception as e:
            return False, 0, f"Halcon CLI 调用失败: {e}"

    # ──────────────────────────────
    # 方式3: Mock（前后端联调用）
    # ──────────────────────────────
    def _run_mock(self, image_path: str) -> tuple:
        """
        无 Halcon 环境时返回模拟数据，方便前端开发调试
        """
        # 模拟根据文件名后缀返回不同结果
        name = os.path.basename(image_path).lower()
        if "demo" in name or "test" in name:
            return True, 42, ""
        return True, 5, ""
