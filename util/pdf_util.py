from typing import Dict

import fitz  # PyMuPDF


class PdfReplacer:
    def __init__(self, replace_dict: Dict[str, str], fontsize: int = 10, color=(0, 0, 0)):
        """
        初始化 PDF 替换器
        :param replace_dict: 替换字典，格式为 {"原文本": "新文本"}
        :param fontsize: 插入文本的字号，默认 10
        :param color: 插入文本的颜色，默认黑色 (0, 0, 0)
        """
        self.replace_dict = replace_dict
        self.fontsize = fontsize
        self.color = color

    def _replace_text_on_page(self, page):
        """内部私有方法：处理单页的文本查找、擦除和写入"""
        for target_text, new_text in self.replace_dict.items():
            # 查找当前目标文本的所有坐标位置
            text_instances = page.search_for(target_text)

            for inst in text_instances:
                # 添加遮盖（Redaction），彻底擦除底层文本
                page.add_redact_annot(inst)
                # 应用遮盖（默认填充白色）
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

                # 如果新文本不为空，则在擦除的位置写入新内容
                if new_text:
                    page.insert_text(
                        fitz.Point(inst.x0, inst.y1 - 2),  # 写入起点基线
                        new_text,
                        fontsize=self.fontsize,
                        color=self.color
                    )

    def process_file(self, input_pdf_path: str, output_pdf_path: str):
        """
        处理单个 PDF 文件的替换并保存
        """
        doc = fitz.open(input_pdf_path)

        # 遍历每一页
        for page in doc:
            self._replace_text_on_page(page)

        # 保存文件
        doc.save(output_pdf_path, garbage=4, deflate=True)
        doc.close()
        print(f"批量替换完成！新文件已保存至: {output_pdf_path}")

    def batch_process(self, file_tasks: Dict[str, str]):
        """
        批量处理多个文件
        :param file_tasks: 文件任务字典，格式为 {"输入路径": "输出路径"}
        """
        for input_path, output_path in file_tasks.items():
            self.process_file(input_path, output_path)


if __name__ == '__main__':
    # 替换规则
    my_replace_rules = {"8313.00": ""}

    # 文件任务映射
    tasks = {
        "origin/劳动合同书_已签.pdf": "replace/劳动合同书_已签.pdf",
        "origin/劳动合同书_未签.pdf": "replace/劳动合同书_未签.pdf",
        "origin/作废协议_未签.pdf": "replace/作废协议_未签.pdf"
    }

    # 实例化并执行批量替换
    replacer = PDFReplacer(replace_dict=my_replace_rules)
    replacer.batch_process(tasks)
