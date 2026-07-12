import pytest
from pptx import Presentation

# 假设你的工具类在 util.pptx_util 路径下
from util.pptx_util import PptxReplacer


@pytest.fixture(autouse=True)
def setup_pptx_environment(self, tmp_path):
    """【前置/后置固件】在独立的临时沙盒目录下构建测试 PPTX 模板，测试后自动销毁"""
    # 1. 利用 pytest 传入的 tmp_path 动态生成临时文件绝对路径 (Path 对象)
    self.input_path = tmp_path / "template.pptx"
    self.output_path = tmp_path / "output.pptx"

    # 2. 内存中构建包含文本占位符的简单 PPT 骨架
    prs = Presentation()
    blank_slide_layout = prs.slide_layouts[6]  # 选用空白布局
    slide = prs.slides.add_slide(blank_slide_layout)

    # 添加一个测试文本框，写入占位符文本
    tx_box = slide.shapes.add_textbox(0, 0, 100, 100)
    tf = tx_box.text_frame
    tf.text = "Hello {{name}}!"

    # 将物理文件保存在临时目录下
    prs.save(str(self.input_path))

    # 3. 移交控制权给下方的测试用例
    yield

    # 4. TearDown 后置清理：tmp_path 会由 pytest 自动进行目录级的物理删除


def test_text_replacement_success(self):
    """测试场景：验证 PPTX 内的文本占位符是否能被精准识别并成功替换"""
    # 准备替换的业务数据
    text_data = {"{{name}}": "Alex"}
    image_data = {}

    # 实例化类并传入参数（将 Path 对象转换为标准的字符串路径）
    replacer = PptxReplacer(str(self.input_path), text_data, image_data)
    replacer.run(str(self.output_path))

    # 断言 1：输出的 PPTX 文件必须真实存在
    assert self.output_path.exists() is True

    # 断言 2：重新读取生成的 PPT，深入元素内部检查内容是否被替换
    prs_output = Presentation(str(self.output_path))
    slide = prs_output.slides[0]
    shape = slide.shapes[0]

    # 精准断言：占位符文本已被成功解析并重写为 Alex
    assert shape.text_frame.text == "Hello Alex!"
