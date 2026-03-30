import type { Metadata } from 'next';
import { Inspector } from 'react-dev-inspector';
import { ThemeProvider } from 'next-themes';
import './globals.css';
import { Toaster } from '@/components/ui/sonner';

export const metadata: Metadata = {
  title: {
    default: 'QQ智能助手 | 管理平台',
    template: '%s | QQ智能助手',
  },
  description:
    '基于本地大语言模型的QQ智能助手管理平台，支持个性化风格定制和历史记录管理。',
  keywords: [
    'QQ机器人',
    '智能助手',
    '大语言模型',
    'LoRA微调',
    '个性化聊天',
  ],
  authors: [{ name: 'QQ智能助手团队' }],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const isDev = process.env.COZE_PROJECT_ENV === 'DEV';

  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <body className={`antialiased`}>
        <ThemeProvider attribute="class" defaultTheme="light">
          {isDev && <Inspector />}
          {children}
          <Toaster />
        </ThemeProvider>
      </body>
    </html>
  );
}
