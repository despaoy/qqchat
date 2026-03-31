'use client';

import { useState, useEffect } from 'react';
import { api, Message, MessagesResponse } from '@/lib/api';

export function useMessages(limit = 20, offset = 0) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchMessages = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getMessages(limit, offset);
      setMessages(data.messages);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : '获取消息记录失败');
      console.error('Failed to fetch messages:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMessages();
  }, [limit, offset]);

  return {
    messages,
    total,
    loading,
    error,
    refetch: fetchMessages,
  };
}
