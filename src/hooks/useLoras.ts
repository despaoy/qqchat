'use client';

import { useState, useEffect } from 'react';
import { api, LoraModel, LorasResponse } from '@/lib/api';

export function useLoras() {
  const [loras, setLoras] = useState<LoraModel[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchLoras = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getLoras();
      setLoras(data.loras);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : '获取LoRA模型失败');
      console.error('Failed to fetch loras:', err);
    } finally {
      setLoading(false);
    }
  };

  const toggleLoraStatus = async (id: string) => {
    try {
      const currentLora = loras.find(l => l.id === id);
      if (!currentLora) {
        throw new Error('LoRA模型不存在');
      }
      const updatedLora = await api.toggleLoraStatus(id, currentLora.status);
      setLoras(prev => prev.map(lora => 
        lora.id === id ? updatedLora : lora
      ));
      return updatedLora;
    } catch (err) {
      setError(err instanceof Error ? err.message : '切换LoRA状态失败');
      console.error('Failed to toggle lora status:', err);
      throw err;
    }
  };

  useEffect(() => {
    fetchLoras();
  }, []);

  return {
    loras,
    total,
    loading,
    error,
    refetch: fetchLoras,
    toggleLoraStatus,
  };
}
