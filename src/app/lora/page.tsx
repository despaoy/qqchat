import { LoraClient } from '@/components/lora/LoraClient';

export const metadata = {
  title: 'LoRA管理 | QQ智能助手',
  description: '管理和训练个性化回复风格模型',
};

export default function LoraPage() {
  return <LoraClient />;
}
