import fitz
import pytest

# 假设你的工具类在 util.pdf_util 路径下
from util.pdf_util import PdfReplacer


@pytest.fixture(autouse=True)
def setup_pdf_environment(self, tmp_path):
    """【前置/后置固件】动态在系统临时目录下构建基础 PDF 骨架，并在测试后自动销毁"""
    # 1. 利用 pytest 传入的 tmp_path 动态生成临时文件绝对路径 (Path 对象)
    self.input_path = tmp_path / "input.pdf"
    self.output_path = tmp_path / "output.pdf"

    # 定义测试用的基础文本快照
    self.raw_text = "Your balance is 8313.00 dollars."

    # 2. 内存中构建包含测试文本的简单 PDF
    doc = fitz.open()
    page = doc.new_page()
    # 在指定坐标注入文本
    page.insert_text(fitz.Point(50, 50), self.raw_text, fontsize=12)
    doc.save(str(self.input_path))
    doc.close()

    # 3. 移交控制权给下方的各个 test_ 方法
    yield

    # 4. TearDown 后置清理：由于使用的是 tmp_path，pytest 会在 session 结束时自动安全清空，
    # 但在面向对象设计中，我们显式声明关闭文件句柄（如果存在的话）是良好的习惯。


def test_pdf_text_removal(self):
    """测试场景 A：验证指定的字符串是否能成功被‘抹除’（替换为空字符串）"""
    # 目标：将敏感数字 "8313.00" 抹除
    replace_dict = {"8313.00": ""}

    # 实例化类并执行核心业务
    replacer = PdfReplacer(replace_dict=replace_dict)
    replacer.process_file(str(self.input_path), str(self.output_path))

    # 断言 1：输出文件必须真实落地存在
    assert self.output_path.exists() is True

    # 断言 2：使用 PyMuPDF 读取输出文件，验证文本确实被擦除
    with fitz.open(str(self.output_path)) as doc_out:
        page_text = doc_out[0].get_text()

    assert "8313.00" not in page_text
    assert (
        "Your balance is" in page_text
    )  # ⚖️ 基准控制：确保上下文其他非相关文本完好无损


def test_pdf_text_substitution(self):
    """测试场景 B：验证指定的字符串是否能成功被‘等字长/新字符串’精准替换"""
    # 目标：将 "8313.00" 篡改/替换为 "100.00"
    replace_dict = {"8313.00": "100.00"}

    # 执行替换
    replacer = PdfReplacer(replace_dict=replace_dict)
    replacer.process_file(str(self.input_path), str(self.output_path))

    # 闭包读取并验证
    with fitz.open(str(self.output_path)) as doc_out:
        page_text = doc_out[0].get_text()

    assert "8313.00" not in page_text
    assert "100.00" in page_text  # ⚖️ 目标断言：确认新字符串已被嵌入
