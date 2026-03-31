import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { ScrollArea } from '@/components/ui/scroll-area';

interface ActivityItem {
  id: string;
  user: string;
  avatar: string;
  message: string;
  reply: string;
  time: string;
  type: 'group' | 'private';
}

const mockActivities: ActivityItem[] = [
  {
    id: '1',
    user: '小明',
    avatar: '',
    message: '你好，能帮我查一下天气吗？',
    reply: '当然可以！今天天气晴朗，气温22-28度。',
    time: '2分钟前',
    type: 'group',
  },
  {
    id: '2',
    user: '小红',
    avatar: '',
    message: '这个功能怎么使用？',
    reply: '请先点击设置按钮，然后选择您需要的选项。',
    time: '5分钟前',
    type: 'private',
  },
  {
    id: '3',
    user: '技术群',
    avatar: '',
    message: '@机器人 解释一下React Hooks',
    reply: 'React Hooks是React 16.8引入的功能，让函数组件也能使用状态和其他React特性...',
    time: '10分钟前',
    type: 'group',
  },
  {
    id: '4',
    user: '小李',
    avatar: '',
    message: '谢谢帮助！',
    reply: '不客气，随时为您服务！😊',
    time: '15分钟前',
    type: 'private',
  },
];

export function RecentActivity() {
  return (
    <Card className="col-span-1 lg:col-span-2">
      <CardHeader>
        <CardTitle>最近活动</CardTitle>
      </CardHeader>
      <CardContent>
        <ScrollArea className="h-[400px] pr-4">
          <div className="space-y-4">
            {mockActivities.map((activity) => (
              <div key={activity.id} className="flex gap-4">
                <Avatar className="h-10 w-10">
                  <AvatarImage src={activity.avatar} />
                  <AvatarFallback>{activity.user[0]}</AvatarFallback>
                </Avatar>
                <div className="flex-1 space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-medium">{activity.user}</span>
                    <span className="text-xs text-muted-foreground">{activity.time}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      activity.type === 'group' ? 'bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300' : 'bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300'
                    }`}>
                      {activity.type === 'group' ? '群聊' : '私聊'}
                    </span>
                  </div>
                  <p className="text-sm text-muted-foreground">{activity.message}</p>
                  <div className="bg-muted rounded-lg p-3">
                    <p className="text-sm">{activity.reply}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  );
}
