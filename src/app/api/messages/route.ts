import { NextResponse } from 'next/server';
import { mockMessages } from '@/lib/mockData';

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const search = searchParams.get('search');
  const sessionType = searchParams.get('sessionType');
  const lora = searchParams.get('lora');

  let filtered = [...mockMessages];

  if (search) {
    filtered = filtered.filter(m => 
      m.message.includes(search) || m.reply.includes(search) || m.userName.includes(search)
    );
  }

  if (sessionType && sessionType !== 'all') {
    filtered = filtered.filter(m => m.sessionType === sessionType);
  }

  if (lora && lora !== 'all') {
    filtered = filtered.filter(m => m.loraName === lora);
  }

  return NextResponse.json({
    messages: filtered,
    total: filtered.length,
  });
}
