from pptx import Presentation


class PptxReplacer:
    def __init__(self, input_path: str, text_data: dict, image_data: dict):
        """
        初始化 PPTX 替换器
        :param input_path: 输入 PPT 模板路径
        :param text_data: 文本替换字典 {占位符: 新文本}
        :param image_data: 图片替换字典 {占位符: 图片路径}
        """
        self.input_path = input_path
        self.text_data = text_data
        self.image_data = image_data
        self.prs = None

    def load_presentation(self):
        """加载 PPT 文件"""
        self.prs = Presentation(pptx=self.input_path)

    def _replace_image_if_matched(self, slide, shape) -> bool:
        """
        内部私有方法：检查并替换图片。如果成功替换，返回 True 并删除原文本框。
        """
        for key, img_path in self.image_data.items():
            if key in shape.text_frame.text:
                # 获取原位置坐标
                left, top, width, height = (
                    shape.left,
                    shape.top,
                    shape.width,
                    shape.height,
                )
                # 插入图片（保持宽度，高度自适应）
                slide.shapes.add_picture(
                    image_file=img_path, left=left, top=top, width=width, height=height
                )
                # 从幻灯片中移除该占位文本框
                sp = shape._element
                sp.getparent().remove(sp)
                return True
        return False

    def _replace_text_content(self, shape):
        """内部私有方法：遍历段落和 Run 进行普通文本替换"""
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                for key, value in self.text_data.items():
                    if key in run.text:
                        run.text = run.text.replace(key, value)

    def execute_replacement(self):
        """执行核心替换逻辑"""
        if not self.prs:
            self.load_presentation()

        for slide in self.prs.slides:
            # 使用 list(slide.shapes) 防止迭代时删除元素引发逻辑错误
            for shape in list(slide.shapes):
                # 仅处理包含文本框的形状
                if not shape.has_text_frame:
                    continue

                # 逻辑 1：处理图片替换
                if self._replace_image_if_matched(slide, shape):
                    continue

                # 逻辑 2：处理普通文本替换
                self._replace_text_content(shape)

    def save(self, output_path: str):
        """保存修改后的 PPT 文件"""
        if not self.prs:
            raise ValueError("没有检测到已加载或处理的 PPT 对象，请先执行替换。")
        self.prs.save(file=output_path)
        print(f"PPT 已成功保存至: {output_path}")

    def run(self, output_path: str):
        """一键式工作流：加载 -> 替换 -> 保存"""
        self.load_presentation()
        self.execute_replacement()
        self.save(output_path)
