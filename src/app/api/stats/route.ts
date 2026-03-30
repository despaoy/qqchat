import { NextResponse } from 'next/server';
import { mockSystemStats, mockActivityData, mockServices } from '@/lib/mockData';

export async function GET() {
  return NextResponse.json({
    stats: mockSystemStats,
    activity: mockActivityData,
    services: mockServices,
  });
}
