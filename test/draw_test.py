from app.utils.mindmap.summary import Summary
from app.utils.mindmap.draw import main_from_string
from PyQt5.QtWidgets import QApplication
import sys

if __name__ == "__main__":
    app = QApplication.instance() or QApplication(sys.argv)
    chat_instance = Summary()
    
    # with open("./mind_map/content.txt", "r", encoding="utf-8") as f:
    #     long_text = f.read()

    long_text = input("请输入要总结的内容：")
    md_result = chat_instance.generate_markdown(long_text)
    main_from_string(md_result, "mind_map")
    print("思维导图生成完成！")