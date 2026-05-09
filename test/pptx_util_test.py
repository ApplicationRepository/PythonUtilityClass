import getpass
from datetime import datetime

from util import pptx_util

if __name__ == '__main__':
    # --- 数据准备 ---
    current_user = getpass.getuser()
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 文本替换字典
    text_dict = {
        "{{title}}": "季度销售汇报",
        "{{name}}": current_user,
        "{{time}}": current_time
    }

    # 图片替换字典 (Key 是 PPT 里的占位文本，Value 是本地图片路径)
    image_dict = {
        "{{logo}}": "1.png"
    }

    # 文件路径
    input_ppt = 'template.pptx'
    output_ppt = 'output.pptx'

    # --- 执行 ---
    pptx_util.replace_pptx_content(
        input_path=input_ppt,
        text_data=text_dict,
        image_data=image_dict,
        output_path=output_ppt
    )
