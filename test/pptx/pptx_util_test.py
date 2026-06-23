import os

import pytest
from pptx import Presentation

from util.pptx_util import PptxReplacer

# ==============================================================================
# 1. 设置环境
# ==============================================================================


@pytest.fixture
def set_env():
    """测试前准备一个简单的临时 PPT 模板，测试后自动清理"""
    input_path = "template.pptx"
    output_path = "output.pptx"

    # 创建一个包含占位符的临时 PPT
    prs = Presentation()
    blank_slide_layout = prs.slide_layouts[6]  # 空白布局
    slide = prs.slides.add_slide(blank_slide_layout)

    # 添加一个文本框，包含文本占位符
    txBox = slide.shapes.add_textbox(0, 0, 100, 100)
    tf = txBox.text_frame
    tf.text = "Hello {{name}}!"

    prs.save(input_path)

    # 将路径传递给测试函数
    yield input_path, output_path

    # 测试结束后的环境清理（TearDown）
    for path in [input_path, output_path]:
        if os.path.exists(path):
            os.remove(path)


# ==============================================================================
# 2. 编写测试用例（直接使用标准 assert 关键字）
# ==============================================================================
def test_text_replacement(set_env):
    """测试文本是否能成功替换"""
    input_path, output_path = set_env

    # 准备替换数据
    text_data = {"{{name}}": "Alex"}
    image_data = {}

    # 实例化并运行你的 PPTXReplacer 类
    replacer = PptxReplacer(input_path, text_data, image_data)
    replacer.run(output_path)

    # 验证：断言输出文件已经生成
    assert os.path.exists(output_path) is True

    # 验证：重新读取生成的 PPT，检查内容是否被替换
    prs_output = Presentation(output_path)
    slide = prs_output.slides[0]
    shape = slide.shapes[0]

    # 断言文本已被成功替换为 Alex
    assert shape.text_frame.text == "Hello Alex!"
