'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { api, ActivityResponse } from '@/lib/api';

// 创建空的默认数据
const emptyActivityData = [
  { time: '00:00', messages: 0, replies: 0 },
  { time: '04:00', messages: 0, replies: 0 },
  { time: '08:00', messages: 0, replies: 0 },
  { time: '12:00', messages: 0, replies: 0 },
  { time: '16:00', messages: 0, replies: 0 },
  { time: '20:00', messages: 0, replies: 0 },
  { time: '23:00', messages: 0, replies: 0 },
];

export function ActivityChart() {
  const [chartData, setChartData] = useState<ActivityResponse['activity']>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const data = await api.stats.getActivity();
        setChartData(data.activity);
      } catch (error) {
        console.error('Failed to fetch activity data from API, using empty data:', error);
        setChartData(emptyActivityData);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  return (
    <Card>
      <CardHeader>
        <CardTitle>今日活动趋势</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-[300px]">
          {loading ? (
            <div className="flex items-center justify-center h-full text-muted-foreground">
              加载中...
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="time" stroke="var(--muted-foreground)" fontSize={12} />
                <YAxis stroke="var(--muted-foreground)" fontSize={12} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--card)',
                    border: '1px solid var(--border)',
                    borderRadius: 'var(--radius)',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="messages"
                  stroke="var(--chart-1)"
                  strokeWidth={2}
                  name="收到消息"
                />
                <Line
                  type="monotone"
                  dataKey="replies"
                  stroke="var(--chart-2)"
                  strokeWidth={2}
                  name="回复消息"
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
