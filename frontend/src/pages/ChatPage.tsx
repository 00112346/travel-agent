import { useState, useRef, useEffect } from 'react'
import {
  SendOutlined,
  RobotOutlined,
  UserOutlined,
  LoadingOutlined,
} from '@ant-design/icons'
import { Input, Button, Card, Spin, Typography, Tag, Space } from 'antd'
import { sendChat } from '@/services/api'
import { useChatStore } from '@/store/chatStore'
import { useUserStore } from '@/store/userStore'

const { TextArea } = Input
const { Text, Paragraph } = Typography

interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  plan?: Record<string, unknown>
  recommendations?: Array<{
    id: string
    name: string
    category: string
    price_range: number
    rating: number
    tags: string[]
  }>
}

function ChatPage() {
  const [inputValue, setInputValue] = useState('')
  const [sending, setSending] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const messages = useChatStore((s) => s.messages)
  const addMessage = useChatStore((s) => s.addMessage)
  const sessionId = useChatStore((s) => s.sessionId)
  const setSessionId = useChatStore((s) => s.setSessionId)
  const setLoading = useChatStore((s) => s.setLoading)
  const userId = useUserStore((s) => s.userId)

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Welcome message on mount
  useEffect(() => {
    if (messages.length === 0) {
      addMessage({
        role: 'assistant',
        content: '你好！我是你的旅行规划助手 🌍\n\n告诉我你想去哪里、玩几天、预算多少，我来帮你规划完美的行程！\n\n试试说：\n• "帮我规划一个北京3天的行程"\n• "推荐一些上海好玩的景点"\n• "成都有什么美食推荐"',
      })
    }
  }, [messages.length, addMessage])

  const handleSend = async () => {
    const text = inputValue.trim()
    if (!text || sending) return

    // Add user message
    addMessage({ role: 'user', content: text })
    setInputValue('')
    setSending(true)
    setLoading(true)

    try {
      const response = await sendChat({
        message: text,
        session_id: sessionId || undefined,
        user_id: userId || undefined,
      })

      // Store session ID for subsequent messages
      if (response.session_id && !sessionId) {
        setSessionId(response.session_id)
      }

      // Add assistant response
      const msgData: ChatMessage = {
        id: `resp_${Date.now()}`,
        role: 'assistant',
        content: response.message,
      }

      if (response.plan) {
        msgData.plan = response.plan
      }
      if (response.recommendations) {
        msgData.recommendations = response.recommendations
      }

      addMessage(msgData)
    } catch (error: unknown) {
      addMessage({
        role: 'assistant',
        content: '抱歉，出现了错误。请稍后重试。 😅',
      })
    } finally {
      setSending(false)
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div style={{
      height: '100vh',
      display: 'flex',
      flexDirection: 'column',
      background: '#f0f2f5',
    }}>
      {/* Header */}
      <Card
        style={{
          borderBottom: '1px solid #f0f0f0',
          margin: 0,
          borderRadius: 0,
        }}
        bordered={false}
      >
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '12px 24px',
        }}>
          <Space>
            <span style={{ fontSize: 24 }}>🌍</span>
            <Text strong style={{ fontSize: 18 }}>Travel Agent</Text>
            <Tag color="blue">AI 驱动</Tag>
          </Space>
          <Text type="secondary" style={{ fontSize: 12 }}>
            {messages.filter((m) => m.role === 'user').length} 条消息
          </Text>
        </div>
      </Card>

      {/* Messages Area */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: '20px 24px',
      }}>
        <Space direction="vertical" style={{ width: '100%' }} size="large">
          {messages.map((msg) => (
            <div
              key={msg.id}
              style={{
                display: 'flex',
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
              }}
            >
              <div style={{
                display: 'flex',
                alignItems: 'flex-start',
                maxWidth: '75%',
                gap: 8,
              }}>
                {msg.role === 'assistant' && (
                  <RobotOutlined style={{ fontSize: 20, color: '#1677ff', marginTop: 4 }} />
                )}
                <Card
                  size="small"
                  style={{
                    background: msg.role === 'user' ? '#1677ff' : '#fff',
                    color: msg.role === 'user' ? '#fff' : undefined,
                    borderRadius: 12,
                  }}
                >
                  <Paragraph
                    style={{
                      margin: 0,
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                    }}
                  >
                    {msg.content}
                  </Paragraph>

                  {/* Render itinerary plan if present */}
                  {msg.plan && (
                    <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid #f0f0f0' }}>
                      <Text strong>📋 行程方案</Text>
                      <pre style={{
                        background: '#f5f5f5',
                        padding: 12,
                        borderRadius: 8,
                        fontSize: 13,
                        overflowX: 'auto',
                        marginTop: 8,
                      }}>
                        {JSON.stringify(msg.plan, null, 2)}
                      </pre>
                    </div>
                  )}

                  {/* Render recommendations if present */}
                  {msg.recommendations && msg.recommendations.length > 0 && (
                    <div style={{ marginTop: 12 }}>
                      <Text strong>🏛️ 推荐景点</Text>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 8 }}>
                        {msg.recommendations.map((r) => (
                          <Tag
                            key={r.id}
                            style={{
                              background: msg.role === 'user' ? 'rgba(255,255,255,0.2)' : undefined,
                              color: msg.role === 'user' ? '#fff' : undefined,
                              padding: '4px 12px',
                              borderRadius: 16,
                            }}
                          >
                            {r.name} ⭐{r.rating} ¥{r.price_range}
                          </Tag>
                        ))}
                      </div>
                    </div>
                  )}
                </Card>
                {msg.role === 'user' && (
                  <UserOutlined style={{ fontSize: 20, color: '#666', marginTop: 4 }} />
                )}
              </div>
            </div>
          ))}

          {sending && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <RobotOutlined style={{ fontSize: 20, color: '#1677ff' }} />
              <Spin indicator={<LoadingOutlined spin />} size="small" />
              <Text type="secondary">正在规划中...</Text>
            </div>
          )}
          <div ref={messagesEndRef} />
        </Space>
      </div>

      {/* Input Area */}
      <div style={{
        padding: '16px 24px',
        background: '#fff',
        borderTop: '1px solid #f0f0f0',
      }}>
        <TextArea
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="描述你的旅行需求，例如：帮我规划一个北京3天的行程..."
          autoSize={{ minRows: 1, maxRows: 4 }}
          onPressEnter={handleSend}
          disabled={sending}
          style={{ fontSize: 15 }}
        />
        <div style={{ textAlign: 'right', marginTop: 8 }}>
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={sending}
            disabled={!inputValue.trim()}
          >
            发送
          </Button>
        </div>
      </div>
    </div>
  )
}

export default ChatPage
