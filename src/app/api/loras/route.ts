import { NextResponse } from 'next/server';
import { mockLoras } from '@/lib/mockData';

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const status = searchParams.get('status');

  let filtered = [...mockLoras];

  if (status && status !== 'all') {
    filtered = filtered.filter(l => l.status === status);
  }

  return NextResponse.json({
    loras: filtered,
  });
}

export async function PUT(request: Request) {
  const body = await request.json();
  const { id, status } = body;

  return NextResponse.json({
    success: true,
    message: status === 'active' ? 'LoRA已激活' : 'LoRA已停用',
  });
}
