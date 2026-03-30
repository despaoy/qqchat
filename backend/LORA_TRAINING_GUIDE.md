# 水菜萌 LoRA 训练框架使用说明

基于 Transformers + PEFT 的 LoRA 微调框架

## 环境准备

### 1. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

或者使用虚拟环境：
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 硬件要求
- **推荐**: NVIDIA GPU (16GB+ VRAM)
- **最低**: 8GB VRAM (需要调整batch_size)
- **CPU**: 也可以运行，但非常慢

## 快速开始

### 1. 检查训练数据
训练数据已经准备好在 `data/minamo_training_final.json`

### 2. 开始训练
```bash
python train_minamo_lora.py
```

使用自定义参数：
```bash
python train_minamo_lora.py --model Qwen/Qwen2.5-7B-Instruct --data ./data/minamo_training_final.json --output ./lora_models --lora_r 16 --epochs 5 --batch_size 2
```

### 3. 训练参数说明
| 参数 | 默认值 | 说明 |
|------|--------|------|
| --model | Qwen/Qwen2.5-7B-Instruct | 基础模型名称 |
| --data | ./data/minamo_training_final.json | 训练数据路径 |
| --output | ./lora_models | 输出目录 |
| --lora_r | 16 | LoRA秩 (8-64) |
| --lora_alpha | 32 | LoRA Alpha (通常是r的2倍) |
| --lr | 2e-4 | 学习率 |
| --batch_size | 2 | 批次大小 (根据显存调整) |
| --epochs | 5 | 训练轮数 |
| --max_length | 1024 | 最大序列长度 |

## 推理使用

### 1. 测试模型
```bash
python infer_minamo_lora.py --lora-path ./lora_models/lora_YYYYMMDD_HHMMSS --test
```

### 2. 交互式聊天
```bash
python infer_minamo_lora.py --lora-path ./lora_models/lora_YYYYMMDD_HHMMSS --chat
```

## 显存优化建议

如果显存不足，可以尝试：

1. **减小batch_size**:
   ```bash
   --batch_size 1
   ```

2. **减小max_length**:
   ```bash
   --max_length 512
   ```

3. **减小LoRA秩**:
   ```bash
   --lora_r 8
   ```

4. **使用梯度累积**:
   已在 `train_lora.py` 中设置为 4

## 文件说明

- `train_lora.py` - 核心LoRA训练脚本
- `train_minamo_lora.py` - 水菜萌训练启动脚本
- `infer_minamo_lora.py` - LoRA模型推理脚本
- `data/minamo_training_final.json` - 水菜萌训练数据
- `requirements.txt` - Python依赖列表

## 训练流程

1. 自动下载基础模型（首次运行）
2. 加载和预处理训练数据
3. 配置LoRA参数
4. 开始训练
5. 保存LoRA权重
6. 生成训练配置文件

## 注意事项

1. **首次运行**: 会自动从Hugging Face下载模型，需要网络连接
2. **模型大小**: Qwen2.5-7B-Instruct 约 13GB (4-bit量化后约 4GB)
3. **训练时间**: 根据硬件配置，可能需要几十分钟到几小时
4. **备份**: 训练完成后建议备份 `lora_models` 目录

## 常见问题

### Q: 显存不足怎么办？
A: 减小batch_size到1，max_length到512，lora_r到8

### Q: 训练很慢怎么办？
A: 确保使用GPU，检查CUDA是否正确安装

### Q: 如何使用训练好的模型？
A: 使用 `infer_minamo_lora.py` 进行推理

### Q: 可以用其他基础模型吗？
A: 可以，修改 --model 参数为其他 Hugging Face 模型名称