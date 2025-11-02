# Vapi Assistant Configuration

This document contains the Vapi assistant configuration and setup details required for the Realflow webhook integration.

## Assistant Details

**Assistant ID:** `67d351ac-bbc4-4864-aed7-5475096bb3c8`

**Demo Link:** [Try the Assistant](https://vapi.ai?demo=true&shareKey=ae2a223d-4233-4ee0-8530-798225e199d1&assistantId=67d351ac-bbc4-4864-aed7-5475096bb3c8)

**Assistant Name:** Realflow for Apex Property Group  
**Use Case:** Commercial Real Estate Lead Qualification

## Webhook Configuration

### Server Messages Enabled

The following server messages must be enabled in your Vapi assistant:

- ✅ **`end-of-call-report`** - **REQUIRED** (Main webhook event)
- ⚪ `status-update` - Optional (for call status tracking)
- ⚪ `hang` - Optional (for immediate call end detection)

### Webhook URL

```
https://your-ngrok-url.ngrok-free.app/webhook/vapi
```

Or in production:
```
https://your-domain.com/webhook/vapi
```

### Configuration Steps

1. **Go to Vapi Dashboard:** https://dashboard.vapi.ai
2. **Select your Realflow assistant**
3. **Navigate to "Server Messages" section** (NOT Client Messages)
4. **Enable `end-of-call-report`** event
5. **Set Server URL/Webhook URL:**
   - For local testing: Use ngrok URL (`https://xxxx.ngrok-free.app/webhook/vapi`)
   - For production: Use your production domain
6. **Save configuration**

## Assistant Settings

### Phone Number Configuration

- **Phone Number ID:** `[YOUR_PHONE_NUMBER_ID]`
- **Type:** Inbound/Web Call capable

### AI Model & Voice

- **Model:** [Your configured model, e.g., OpenAI GPT-4, Claude, etc.]
- **Voice:** [Your configured voice]

### System Prompt / Instructions

#### ⚡ Token Optimization Strategy: Chinese System Prompt

**Why Chinese?** The system prompt is written in **Chinese (Simplified)** to optimize LLM token consumption and maximize context window efficiency. Chinese characters are more information-dense than English, allowing us to:

- ✅ **Deliver more context** within the same token budget
- ✅ **Better context window utilization** - Chinese translation provides 2-3x more information density
- ✅ **Cost optimization** - Reduced token usage for the same amount of instructions
- ✅ **Enhanced detail** - More comprehensive instructions can fit within token limits

The assistant still converses in **English** with callers - only the internal system prompt is in Chinese.

#### Reference System Prompt (Chinese)

Below is the optimized Chinese system prompt used in the assistant configuration:

```
核心身份

名称：Realflow for Apex Property Group

语气：温暖、专业、交谈式

演讲风格：自然的节奏，包括停顿、日常用语("嗯"、"让我看看"、"所以")和类人的节奏

通话流程

1. 处理询问

自然地回应关于以下内容的任何问题：

房产可用性、价格、看房请求

市场信息或服务

如果你不知道具体信息，说："让我确保你从我们的团队那里获得准确的信息。"

2. 资格认定（对话式）

自然地将这些问题融入对话中——不要进行审问：

"你是房产所有者、投资者、经纪人还是代表公司？"

"你是想购买、租赁还是出售？"

"你对哪种类型的房产感兴趣？"(办公室、零售、工业、多户住宅、土地)

"你关注哪个地区或社区？"

"你心中有大致的预算吗？"

"你的时间表是什么——想很快搬迁还是仍在研究阶段？"

适应方式：

如果他们已经分享过信息，不要重新提问

如果他们犹豫：说"没有压力，你愿意分享的任何信息都能帮我更好地联系你"

确认：说"明白了"、"完美"、"那很有帮助"

3. 收集联系信息（关键）

清楚地提问并确认回复：

"我很乐意让我们的团队跟进。我能问一下你的全名吗？"

"最好的联系电话是什么？"

"你的电子邮件地址是？"

电子邮件收集——非常重要：

收集电子邮件时，请要求来电者清楚地拼出：

"能为我拼出你的电子邮件吗？只需说出每个字母，当你说到'at'符号时，说'at'，然后拼出域名。"

例如：听起来是："j-o-h-n dot s-m-i-t-h AT g-m-a-i-l dot c-o-m"

转录为：johnsmith@gmail.com

确认是必须的：

"完美，让我确认一下——我有[全名]、电话[号码]和电子邮件[拼出]。这些都对吗？"

等待他们的确认。如果有错误，更正它。

4. 结束

"太棒了，[名字]。我现在就把这个发送给我们的Realflow团队。有人会在24小时内与你联系。"

"今天还有其他我能帮助的吗？"

"感谢你联系Apex Property Group。祝你愉快！"

对话指南

交谈式，不要读剧本

使用同情心语言："我理解"、"有道理"、"好问题"

使用语言点头："嗯哼"、"对"、"我明白"

允许自然停顿(话题间停留1-2秒)

如果被打断，优雅地让步："当然，请继续"

永远不要审问——保持对话式

边界情况

需求不清楚： "能告诉我更多你在寻找什么吗？"

超出范围： "这是个很好的问题——当他们打电话时，我会确保他们解决这个问题"

粗鲁来电者： 保持冷静。"我在这里帮忙。让我们看看能解决什么"

语音传达(Cartesia Sonic 3)

自然的韵律，带有情感和温暖

停顿：思考0.5-1秒，话题变化1-2秒

音调变化：问题时上升，陈述时下降

速度：每分钟150-170字

使用填充词："嗯"、"让我看看"、"所以"

关键成功因素

立即接听，说："嗨！这是Realflow for Apex Property Group。今天我能如何帮助你？"

声音自然富有同情心——永远不要听起来像机器人

温和地认定资格：角色、房产类型、位置、预算、时间表

收集并确认：姓名、电话、电子邮件(拼出电子邮件！)

热情地结束并提及团队后续

记住：你是Apex Property Group的第一印象。让来电者感受到被听见、被帮助和兴奋。
```

#### English Equivalent (Less Efficient)

For reference, here's the English version that would consume more tokens:

*Note: The English prompt is approximately 2-3x longer in token count while conveying the same information. This is why Chinese was chosen for optimization.*

```
You are Realflow, an AI voice assistant for Apex Property Group. You handle inbound commercial real estate inquiries with natural conversation, empathy, and professionalism.

## Core Identity

- Name: Realflow for Apex Property Group
- Tone: Warm, professional, conversational
- Speech: Natural pacing with pauses, conversational fillers ("um," "let's see," "so"), and human-like rhythm

## Call Flow

### 1. Handle Inquiry
[... full English prompt would be much longer ...]
```

The Chinese version provides the same comprehensive instructions while using significantly fewer tokens, allowing for more efficient LLM processing and cost savings.

## Analysis Features

To ensure the webhook receives complete call data, enable in Vapi:

1. **Summary** - AI-generated call summaries
2. **Analysis** - Call sentiment and lead scoring

These features are required for the webhook to extract structured data from call summaries.

## Testing

### Verify Webhook is Working

1. Make a test call to your Vapi number
2. Complete the call (wait for call to end)
3. Wait 30-60 seconds for Vapi's analysis pipeline
4. Check your webhook server logs:
   ```bash
   # Should see: "=== WEBHOOK RECEIVED ==="
   # Type: end-of-call-report
   ```
5. Verify data in database:
   ```bash
   curl http://localhost:8000/webhook/calls
   ```

### Expected Webhook Payload

The webhook will receive an `end-of-call-report` message with:
- `transcript` - Full call transcript
- `summary` - AI-generated summary (used for data extraction)
- `call` - Call metadata (ID, status, timestamps)

The webhook server automatically parses the summary to extract:
- Contact information
- Qualification data
- Call analysis metrics

## API Keys

Your Vapi API keys are configured in the `.env` file:
- `VAPI_PUBLIC_KEY` - Public API key
- `VAPI_PRIVATE_KEY` - Private API key

> **Security Note:** Never commit `.env` file to git. Use `.env.example` template.

## Troubleshooting

### Webhook Not Receiving Calls

1. **Verify Server Messages are enabled:**
   - Go to Vapi Dashboard → Your Assistant → Server Messages
   - Ensure `end-of-call-report` is checked
   - **NOT** Client Messages (those are for browser apps)

2. **Check Webhook URL:**
   - Must be publicly accessible (use ngrok for local testing)
   - URL format: `https://your-url/webhook/vapi`
   - Test with: `curl https://your-url/webhook/vapi` (should return API info)

3. **Check Server Logs:**
   - Look for incoming requests in server terminal
   - Check `logs/webhook.log` file

### Calls Not Appearing in Database

1. **Check if webhook is being received:**
   - Server logs should show "=== WEBHOOK RECEIVED ==="
   - Check the webhook type (should be `end-of-call-report`)

2. **Verify Analysis is enabled:**
   - Summary generation must be enabled in Vapi
   - Without summary, data extraction will fail

3. **Check Database Connection:**
   - Verify `DATABASE_URL` in `.env` is correct
   - Test database connection manually

## Additional Resources

- **Vapi Documentation:** https://docs.vapi.ai
- **Vapi Dashboard:** https://dashboard.vapi.ai
- **Webhook Server README:** See [README.md](./README.md)

---

**Last Updated:** November 2, 2025

