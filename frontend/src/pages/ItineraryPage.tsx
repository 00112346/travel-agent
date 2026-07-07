import { useParams, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { Card, Tag, Timeline, Typography, Button, Descriptions, Space } from 'antd'
import { ArrowLeftOutlined } from '@ant-design/icons'

const { Title, Text, Paragraph } = Typography

function ItineraryPage() {
  const { planId } = useParams<{ planId: string }>()
  const navigate = useNavigate()
  const [plan, setPlan] = useState<Record<string, unknown> | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // In production, fetch from API: GET /api/planning/:planId
    // For now, simulate with stored data
    const stored = localStorage.getItem(`plan_${planId}`)
    if (stored) {
      setPlan(JSON.parse(stored))
    }
    setLoading(false)
  }, [planId])

  if (loading) {
    return <div style={{ padding: 40, textAlign: 'center' }}>加载中...</div>
  }

  if (!plan) {
    return (
      <div style={{ padding: 40, textAlign: 'center' }}>
        <Title level={4}>未找到行程方案</Title>
        <Button type="primary" onClick={() => navigate('/chat')}>
          返回聊天
        </Button>
      </div>
    )
  }

  return (
    <div style={{ padding: 24, maxWidth: 900, margin: '0 auto' }}>
      <Button
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate('/chat')}
        style={{ marginBottom: 16 }}
      >
        返回聊天
      </Button>

      <Card>
        <Title level={3}>
          🗺️ {plan.destination} — {plan.duration_days}天行程
        </Title>

        <Descriptions
          bordered
          size="small"
          column={2}
          style={{ marginBottom: 24 }}
        >
          <Descriptions.Item label="目的地">{plan.destination}</Descriptions.Item>
          <Descriptions.Item label="天数">{plan.duration_days} 天</Descriptions.Item>
          <Descriptions.Item label="总预算">
            ¥{plan.total_estimated_cost?.toLocaleString()}
          </Descriptions.Item>
        </Descriptions>

        {Array.isArray(plan.days) && (
          <Timeline items={(plan.days as Array<Record<string, unknown>>).map((day) => ({
            key: `第${day.day}天`,
            children: (
              <div>
                {day.date && <Text type="secondary">{day.date}</Text>}
                <div style={{ marginTop: 8 }}>
                  {(day.activities as Array<Record<string, unknown>>)?.map((activity, i) => (
                    <Card
                      key={i}
                      size="small"
                      style={{ marginBottom: 8 }}
                    >
                      <Space>
                        <Text strong>{activity.name}</Text>
                        <Tag>{activity.category}</Tag>
                        <Text type="secondary">¥{activity.price_range}</Text>
                        <Text type="secondary">⭐{activity.rating}</Text>
                      </Space>
                    </Card>
                  ))}
                </div>
              </div>
            ),
          }))} />
        )}
      </Card>
    </div>
  )
}

export default ItineraryPage
