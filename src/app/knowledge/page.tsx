import { KnowledgeClient } from '@/components/knowledge/KnowledgeClient';

export const metadata = {
  title: '知识库 | QQ智能助手',
  description: '管理和检索专业知识文档',
};

export default function KnowledgePage() {
  return <KnowledgeClient />;
}
