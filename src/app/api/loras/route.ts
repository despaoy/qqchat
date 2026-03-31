import { NextResponse } from 'next/server';

const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000';

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const params = new URLSearchParams(searchParams);
    
    const response = await fetch(`${BACKEND_URL}/api/loras?${params.toString()}`);
    if (!response.ok) {
      throw new Error('Failed to fetch loras from backend');
    }
    const data = await response.json();
    return NextResponse.json(data);
  } catch (error) {
    console.error('Error fetching loras:', error);
    return NextResponse.json(
      { error: 'Failed to fetch loras' },
      { status: 500 }
    );
  }
}

// 为LoRA状态切换创建单独的路由文件

