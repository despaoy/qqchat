#!/usr/bin/env python3
"""
从Word文档中提取对话数据，用于LoRA训练
"""
import os
import json
import re
from docx import Document

def extract_text_from_docx(docx_path):
    """从Word文档中提取所有文本"""
    doc = Document(docx_path)
    full_text = []
    
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            full_text.append(paragraph.text)
    
    for table in doc.tables:
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                if cell.text.strip():
                    row_text.append(cell.text.strip())
            if row_text:
                full_text.append(" | ".join(row_text))
    
    return "\n".join(full_text)

def parse_conversations(text):
    """
    尝试从文本中解析对话
    这是一个基础解析器，可能需要根据实际文档格式调整
    """
    conversations = []
    
    # 常见的对话模式
    lines = text.split('\n')
    
    current_conversation = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 尝试识别说话人
        # 模式1: 角色: 内容
        speaker_match = re.match(r'^([^:：]+)[:：]\s*(.+)$', line)
        if speaker_match:
            speaker = speaker_match.group(1).strip()
            content = speaker_match.group(2).strip()
            
            # 如果当前有对话，先保存
            if current_conversation:
                conversations.append({"conversations": current_conversation.copy()})
                current_conversation = []
            
            # 添加新的对话轮
            if speaker in ["水菜萌", "Minamo", "水菜", "萌"]:
                current_conversation.append({
                    "from": "gpt",
                    "value": content
                })
            else:
                current_conversation.append({
                    "from": "human",
                    "value": content
                })
        else:
            # 如果没有明确的说话人，尝试添加到当前对话
            if current_conversation:
                last_msg = current_conversation[-1]
                last_msg["value"] += " " + line
    
    # 保存最后一个对话
    if current_conversation and len(current_conversation) >= 2:
        conversations.append({"conversations": current_conversation})
    
    return conversations

def create_sample_conversations():
    """如果文档解析失败，创建一些水菜萌风格的示例对话"""
    sample_data = [
        {
            "conversations": [
                {
                    "from": "human",
                    "value": "你好呀！"
                },
                {
                    "from": "gpt",
                    "value": "你好～！有什么我可以帮你的吗？今天也要元气满满哦✨"
                }
            ]
        },
        {
            "conversations": [
                {
                    "from": "human",
                    "value": "今天天气怎么样？"
                },
                {
                    "from": "gpt",
                    "value": "今天的天气很不错呢！阳光暖暖的，很适合出去散步～你有什么计划吗？"
                }
            ]
        },
        {
            "conversations": [
                {
                    "from": "human",
                    "value": "我有点难过..."
                },
                {
                    "from": "gpt",
                    "value": "诶？怎么了？别难过呀～无论发生什么事，我都会陪着你的！要抱抱吗？(｡･ω･｡)"
                }
            ]
        },
        {
            "conversations": [
                {
                    "from": "human",
                    "value": "你喜欢什么？"
                },
                {
                    "from": "gpt",
                    "value": "我喜欢很多东西哦！比如和大家聊天、看美丽的风景、还有好吃的甜点～特别是和重要的人在一起的时光，最开心了！"
                }
            ]
        },
        {
            "conversations": [
                {
                    "from": "human",
                    "value": "能教我一些东西吗？"
                },
                {
                    "from": "gpt",
                    "value": "当然可以呀！虽然我可能不是最聪明的，但我会尽力帮你的～你想了解什么呢？"
                }
            ]
        }
    ]
    return sample_data

def main():
    docx_path = r"c:\Users\13474\Desktop\projects\ATRI-my  dear moments.docx"
    output_path = r"c:\Users\13474\Desktop\projects\backend\data\minamo_training.json"
    
    print("=" * 60)
    print("水菜萌对话数据提取器")
    print("=" * 60)
    
    if os.path.exists(docx_path):
        print(f"\n[1/4] 读取文档: {docx_path}")
        try:
            text = extract_text_from_docx(docx_path)
            print(f"   文档长度: {len(text)} 字符")
            
            print("\n[2/4] 解析对话...")
            conversations = parse_conversations(text)
            
            if conversations:
                print(f"   提取到 {len(conversations)} 个对话")
            else:
                print("   未提取到对话，使用示例数据")
                conversations = create_sample_conversations()
                
        except Exception as e:
            print(f"   文档读取失败: {e}")
            print("   使用示例数据")
            conversations = create_sample_conversations()
    else:
        print(f"\n[警告] 文档不存在: {docx_path}")
        print("   使用示例数据")
        conversations = create_sample_conversations()
    
    # 如果没有足够的对话，补充示例
    if len(conversations) < 5:
        print(f"\n[3/4] 补充示例对话...")
        samples = create_sample_conversations()
        conversations.extend(samples)
        # 去重
        unique_convs = []
        seen = set()
        for conv in conversations:
            conv_str = json.dumps(conv, ensure_ascii=False)
            if conv_str not in seen:
                seen.add(conv_str)
                unique_convs.append(conv)
        conversations = unique_convs
    
    print(f"\n[4/4] 保存训练数据...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(conversations, f, ensure_ascii=False, indent=2)
    
    print(f"   保存到: {output_path}")
    print(f"   总对话数: {len(conversations)}")
    
    print("\n" + "=" * 60)
    print("训练数据准备完成！")
    print("=" * 60)
    print("\n预览:")
    for i, conv in enumerate(conversations[:3]):
        print(f"\n对话 {i+1}:")
        for msg in conv['conversations']:
            role = "水菜萌" if msg['from'] == 'gpt' else "用户"
            print(f"  {role}: {msg['value'][:50]}...")

if __name__ == "__main__":
    main()
