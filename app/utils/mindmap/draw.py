import markdown
from bs4 import BeautifulSoup
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QImage, QLinearGradient
from PyQt5.QtCore import Qt, QRect
import sys

class Node:
    def __init__(self, text, level):
        self.text = text
        self.level = level
        self.children = []
        self.x = 0
        self.y = 0
        self.width = 0
        self.height = 0
        self.parent = None

class MindMap:
    def __init__(self):
        self.root = None
        self.node_margin = 100  # 增加节点垂直间距
        self.level_margin = 300  # 增加层级水平间距
        self.min_node_width = 200  # 增加节点宽度
        self.node_height = 60  # 增加节点高度
        self.colors = [  # 为不同层级设置不同颜色
            {"bg": "#6ec6ff", "border": "#fff"},
            {"bg": "#4dd786", "border": "#fff"},
            {"bg": "#d7a789", "border": "#fff"},
            {"bg": "#f382ea", "border": "#fff"},
            {"bg": "#909399", "border": "#fff"},
        ]
        
    def parse_markdown(self, md_file):
        with open(md_file, 'r', encoding='utf-8') as f:
            md_text = f.read()
            
        html = markdown.markdown(md_text)
        soup = BeautifulSoup(html, 'html.parser')
        headers = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        
        # 构建树结构
        last_nodes = [None] * 6  # 记录每个层级的最后一个节点
        for header in headers:
            level = int(header.name[1]) - 1  # 转换为0-based索引
            text = header.text.strip()
            node = Node(text, level)
            
            if level == 0:
                self.root = node
            else:
                parent = last_nodes[level - 1]
                if parent:
                    parent.children.append(node)
                    node.parent = parent
                    
            last_nodes[level] = node

    def parse_markdown_from_string(self, md_text):
        html = markdown.markdown(md_text)
        soup = BeautifulSoup(html, 'html.parser')
        headers = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        
        # 构建树结构
        last_nodes = [None] * 6  # 记录每个层级的最后一个节点
        for header in headers:
            level = int(header.name[1]) - 1  # 转换为0-based索引
            text = header.text.strip()
            node = Node(text, level)
            
            if level == 0:
                self.root = node
            else:
                parent = last_nodes[level - 1]
                if parent:
                    parent.children.append(node)
                    node.parent = parent
                    
            last_nodes[level] = node
            
# ...existing code...
    def calculate_layout(self):
        """计算节点位置"""
        if not self.root:
            return
            
        app = QApplication.instance() or QApplication(sys.argv)
        font = QFont("Microsoft YaHei", 12, QFont.Medium)
        metrics = app.fontMetrics()
        
        def calculate_size(node):
            text_width = metrics.width(node.text) + 60
            node.width = text_width  # 由文本长度直接决定节点宽度
            node.height = self.node_height
            
            total_height = 0
            max_child_height = 0
            for child in node.children:
                calculate_size(child)
                max_child_height = max(max_child_height, child.total_height)
                margin = self.node_margin * (1.5 - child.level * 0.1)  # 增加基础间距
                total_height += child.total_height + margin
            
            if node.children:
                node.total_height = max(total_height, max_child_height)
            else:
                node.total_height = node.height
                
        def arrange_nodes(node, x, y):
            node.x = x
            
            if not node.children:
                node.y = y
                return y + node.height
            
            current_y = y
            last_bottom = y
            
            # 首先计算每个子节点的理想位置
            child_positions = []
            for child in node.children:
                # 动态计算垂直间距
                spacing = self.node_margin * (1.5 - child.level * 0.1)
                if current_y < last_bottom + spacing:
                    current_y = last_bottom + spacing
                
                child_positions.append((child, current_y))
                last_bottom = current_y + child.total_height
                current_y = last_bottom
            
            # 调整子节点位置，确保均匀分布
            if child_positions:
                total_height = last_bottom - y
                if len(child_positions) > 1:
                    available_space = total_height - sum(c.total_height for c in node.children)
                    spacing = available_space / (len(child_positions) - 1)
                    
                    # 重新分配位置
                    current_y = y
                    for i, (child, _) in enumerate(child_positions):
                        child_positions[i] = (child, current_y)
                        current_y += child.total_height + spacing
            
            # 放置子节点时，增加对 node.width 的考虑
            level_offset = max(self.level_margin * (1 + 0.1 * node.level), node.width + 50)
            for child, child_y in child_positions:
                arrange_nodes(child, x + level_offset, child_y)
            
            # 将当前节点居中于其子节点
            if node.children:
                first_child = child_positions[0][0]
                last_child = child_positions[-1][0]
                node.y = (first_child.y + last_child.y + last_child.height) / 2 - node.height / 2
            
            return last_bottom

        # 计算初始大小
        calculate_size(self.root)
        
        # 计算画布尺寸和起始位置
        canvas_height = self.root.total_height + 200
        start_x = 50
        start_y = 50  # 从顶部开始布局
        
        arrange_nodes(self.root, start_x, start_y)

# ...existing code...

    def draw(self, output_file):
        """绘制思维导图"""
        if not self.root:
            return
            
        # 修改边界计算逻辑
        max_x = self.root.x + self.root.width
        max_y = self.root.y + self.root.height
        min_y = self.root.y
        
        def get_bounds(node):
            nonlocal max_x, max_y, min_y
            # 更新边界值
            max_x = max(max_x, node.x + node.width)
            max_y = max(max_y, node.y + node.height)
            min_y = min(min_y, node.y)
            
            for child in node.children:
                get_bounds(child)
        
        get_bounds(self.root)
        
        # 添加边距
        padding = 100
        width = int(max_x + padding)
        height = int(max_y - min_y + padding * 2)
        
        # 创建画布，确保尺寸合理
        image = QImage(max(100, width), max(100, height), QImage.Format_RGB32)
        image.fill(Qt.white)
        
        # 如果需要，调整所有节点的y坐标
        if min_y < padding:
            offset_y = padding - min_y
            def adjust_y(node):
                node.y += offset_y
                for child in node.children:
                    adjust_y(child)
            adjust_y(self.root)
        
        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setFont(QFont("Microsoft YaHei", 12, QFont.Medium))
        
        def draw_node(node):
            # 绘制优化的连接线
            if node.parent:
                painter.setPen(QPen(QColor("#666666"), 2, Qt.SolidLine))  # 加粗连接线
                
                # 使用贝塞尔曲线替代直线
                start_x = int(node.parent.x + node.parent.width)
                start_y = int(node.parent.y + node.parent.height/2)
                end_x = int(node.x)
                end_y = int(node.y + node.height/2)
                
                control_x = start_x + (end_x - start_x) / 2
                painter.drawLine(start_x, start_y, end_x, end_y)
            
            # 设置节点渐变色
            color = self.colors[min(node.level, len(self.colors)-1)]
            gradient = QLinearGradient(node.x, node.y, node.x + node.width, node.y + node.height)
            gradient.setColorAt(0, QColor(color["bg"]))
            gradient.setColorAt(1, QColor(color["bg"]).lighter(120))
            
            # 绘制节点阴影
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(0, 0, 0, 30))
            painter.drawRoundedRect(
                int(node.x + 2), int(node.y + 2),
                int(node.width), int(node.height),
                15, 15
            )
            
            # 绘制节点主体
            painter.setPen(QPen(QColor(color["border"]), 2))
            painter.setBrush(gradient)
            painter.drawRoundedRect(
                int(node.x), int(node.y),
                int(node.width), int(node.height),
                15, 15
            )
            
            # 绘制文本
            painter.setPen(Qt.white)  # 白色文字
            painter.setFont(QFont("Microsoft YaHei", 12, QFont.Medium))
            painter.drawText(
                QRect(int(node.x), int(node.y), int(node.width), int(node.height)),
                Qt.AlignCenter,
                node.text
            )
            
            for child in node.children:
                draw_node(child)
                
        draw_node(self.root)
        painter.end()
        
        # 保存图像
        image.save(f"{output_file}.png")
        print(f"思维导图已保存为: {output_file}.png")



# 测试用
def main():
    mind_map = MindMap()
    
    try:
        mind_map.parse_markdown('./mind_map/test.md')
        mind_map.calculate_layout()
        mind_map.draw('mind_map')
        print("已完成思维导图生成！请查看 mind_map.png")
    except FileNotFoundError:
        print("错误: 未找到test.md文件!")
        sys.exit(1)
    except Exception as e:
        print(f"发生错误: {str(e)}")
        print("详细错误信息:", sys.exc_info())
        sys.exit(1)

def main_from_string(md_text, output_file="mind_map"):
    mind_map = MindMap()
    mind_map.parse_markdown_from_string(md_text)
    mind_map.calculate_layout()
    mind_map.draw(output_file)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    main()
