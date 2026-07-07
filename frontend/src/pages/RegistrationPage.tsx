import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Form,
  Input,
  Button,
  Select,
  Space,
  Typography,
  Card,
  message,
  Radio,
} from 'antd'
import { UserOutlined, MailOutlined, SmileOutlined, DollarOutlined } from '@ant-design/icons'
import { registerUser } from '@/services/api'
import { useUserStore } from '@/store/userStore'

const { Title, Text } = Typography

// Interest options for the questionnaire
const INTEREST_OPTIONS = [
  '文化', '历史', '博物馆', '美食', '逛街', '摄影', '自然',
  '户外', '海滩', '艺术', '亲子', '浪漫', '购物', '动物',
  '温泉', '宗教', '徒步', '登山', '游泳', '潜水',
]

// Travel style options
const STYLE_OPTIONS = [
  { value: 'budget', label: '💰 穷游经济' },
  { value: 'luxury', label: '💎 奢华高端' },
  { value: 'leisure', label: '🧘 休闲放松' },
  { value: 'adventure', label: '🏔️ 冒险探索' },
  { value: 'cultural', label: '🏛️ 文化深度' },
  { value: 'family', label: '👨‍👩‍👧‍👦 亲子家庭' },
  { value: 'romantic', label: '❤️ 浪漫情侣' },
  { value: 'foodie', label: '🍜 美食达人' },
  { value: 'shopping', label: '🛍️ 购物狂' },
  { value: 'hiking', label: '🥾 徒步登山' },
  { value: 'beach', label: '🏖️ 海滩度假' },
  { value: 'backpacker', label: '🎒 背包客' },
]

const BUDGET_OPTIONS = [
  { label: '¥1000 以内', value: { min_budget: 0, max_budget: 1000 } },
  { label: '¥1000-3000', value: { min_budget: 1000, max_budget: 3000 } },
  { label: '¥3000-5000', value: { min_budget: 3000, max_budget: 5000 } },
  { label: '¥5000-10000', value: { min_budget: 5000, max_budget: 10000 } },
  { label: '¥10000+', value: { min_budget: 10000, max_budget: 99999 } },
]

function RegistrationPage() {
  const navigate = useNavigate()
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const setProfile = useUserStore((s) => s.setProfile)

  const handleSubmit = async (values: Record<string, unknown>) => {
    setLoading(true)
    try {
      const response = await registerUser({
        name: values.name as string,
        email: values.email as string,
        interests: (values.interests as string[]) || [],
        travel_styles: (values.travelStyles as string[]) || ['leisure'],
        budget_range: values.budgetRange as { min_budget: number; max_budget: number },
      })

      // Save user profile to store
      setProfile({
        user_id: response.user_id,
        name: values.name as string,
        email: values.email as string,
        interests: response.interests,
        travel_styles: response.travel_styles,
        budget_range: values.budgetRange as { min_budget: number; max_budget: number },
      })

      // Persist to localStorage
      localStorage.setItem('travel_agent_user_id', response.user_id)

      message.success('注册成功！开始规划您的旅行吧 🎉')
      navigate('/chat')
    } catch (error: unknown) {
      message.error(error instanceof Error ? error.message : '注册失败，请重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      padding: 20,
    }}>
      <Card
        style={{
          width: 520,
          maxWidth: '100%',
          boxShadow: '0 20px 60px rgba(0,0,0,0.3)',
        }}
      >
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <Title level={2} style={{ color: '#1677ff' }}>
            🌍 Travel Agent
          </Title>
          <Text type="secondary">欢迎！请先完成兴趣问卷，为您定制个性化推荐</Text>
        </div>

        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          size="large"
        >
          <Form.Item
            name="name"
            label="姓名"
            rules={[{ required: true, message: '请输入姓名' }]}
          >
            <Input prefix={<UserOutlined />} placeholder="您的姓名" />
          </Form.Item>

          <Form.Item
            name="email"
            label="邮箱"
            rules={[
              { required: true, message: '请输入邮箱' },
              { type: 'email', message: '请输入有效的邮箱地址' },
            ]}
          >
            <Input prefix={<MailOutlined />} placeholder="your@email.com" />
          </Form.Item>

          <Form.Item
            name="interests"
            label="🎯 您的旅行兴趣（可多选）"
            rules={[{ required: true, message: '请选择至少一个兴趣' }]}
          >
            <Select
              mode="multiple"
              placeholder="选择您感兴趣的旅行主题"
              options={INTEREST_OPTIONS.map((i) => ({ label: i, value: i }))}
              maxTagCount="responsive"
            />
          </Form.Item>

          <Form.Item
            name="travelStyles"
            label="✈️ 旅行风格"
            rules={[{ required: true, message: '请选择旅行风格' }]}
          >
            <Radio.Group options={STYLE_OPTIONS} optionRender={({ label, value }) => (
              <Space>{label}</Space>
            )} />
          </Form.Item>

          <Form.Item
            name="budgetRange"
            label={<><DollarOutlined /> 人均预算</>}
            rules={[{ required: true, message: '请选择预算范围' }]}
          >
            <Select
              options={BUDGET_OPTIONS}
              placeholder="选择您的预算范围"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              block
              size="large"
              style={{ fontSize: 16, fontWeight: 'bold' }}
            >
              开始旅行规划 ✨
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  )
}

export default RegistrationPage
