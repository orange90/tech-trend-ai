import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { Toaster } from 'react-hot-toast'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'TechTrend AI - 智能科技热点推送工具',
  description: '基于AI技术的智能科技资讯聚合与个性化推送工具，帮助您每日获取精准的科技热点选题。',
  keywords: '科技新闻,AI推荐,个性化推送,选题工具,科技资讯',
  authors: [{ name: 'TechTrend AI Team' }],
  viewport: 'width=device-width, initial-scale=1',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-CN">
      <body className={inter.className}>
        <div className="min-h-screen bg-gray-50">
          {children}
        </div>
        <Toaster position="top-right" />
      </body>
    </html>
  )
}
