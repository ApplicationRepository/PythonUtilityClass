import os

import fitz
import pytest

from util.pdf_util import PdfReplacer


# ==============================================================================
# 1. 设置环境
# ==============================================================================

@pytest.fixture
def set_env():
    """测试前动态创建一个临时 PDF 文件，测试后自动删除"""
    input_path = "input.pdf"
    output_path = "output.pdf"

    # 1. 创建一个包含测试文本的简单 PDF
    doc = fitz.open()
    page = doc.new_page()
    # 在页面中写入已知文本
    page.insert_text(fitz.Point(50, 50), "Your balance is 8313.00 dollars.", fontsize=12)
    doc.save(input_path)
    doc.close()

    # 2. 将控制权交给测试函数
    yield input_path, output_path

    # 3. 后置清理（TearDown）：删除生成的临时文件
    for path in [input_path, output_path]:
        if os.path.exists(path):
            os.remove(path)


# ==============================================================================
# 2. 编写测试用例
# ==============================================================================
def test_pdf_text_removal(set_env):
    """验证指定的字符串是否成功被删除（替换为空字符串）"""
    input_path, output_path = set_env

    # 目标：将 "8313.00" 抹除
    replace_dict = {"8313.00": ""}

    # 实例化类并执行
    replacer = PdfReplacer(replace_dict=replace_dict)
    replacer.process_file(input_path, output_path)

    # 断言 1：输出文件必须成功生成
    assert os.path.exists(output_path) is True

    # 断言 2：读取输出文件，验证文本确实被擦除
    doc_out = fitz.open(output_path)
    page_text = doc_out[0].get_text()
    doc_out.close()

    assert "8313.00" not in page_text
    assert "Your balance is" in page_text  # 确保其他文本没被误删


def test_pdf_text_substitution(set_env):
    """验证指定的字符串是否成功被‘替换’为新字符串"""
    input_path, output_path = set_env

    # 目标：将 "8313.00" 替换为 "100.00"
    replace_dict = {
        "8313.00": "100.00"
    }

    replacer = PdfReplacer(replace_dict=replace_dict)
    replacer.process_file(input_path, output_path)

    # 读取并验证
    doc_out = fitz.open(output_path)
    page_text = doc_out[0].get_text()
    doc_out.close()

    assert "8313.00" not in page_text
    assert "100.00" in page_text
