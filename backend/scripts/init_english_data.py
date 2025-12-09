# -*- coding: utf-8 -*-
"""
添加英语学习模块初始数据
"""
import json
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.learning import (
    ListeningMaterial, ReadingArticle, SpeakingScenario, SpeakingSentence
)

db = SessionLocal()

# 添加听力材料
if db.query(ListeningMaterial).count() == 0:
    materials = [
        ListeningMaterial(
            title="Daily Conversation",
            description="日常对话练习，适合初学者",
            audio_text="A: Good morning! How are you today?\nB: I'm doing great, thank you! How about you?\nA: I'm fine, thanks. Are you going to the library today?\nB: Yes, I need to return some books and borrow some new ones.\nA: That sounds great. Can I come with you?\nB: Of course! Let's go together.",
            audio_translation="A: 早上好！你今天怎么样？\nB: 我很好，谢谢！你呢？\nA: 我也很好，谢谢。你今天要去图书馆吗？\nB: 是的，我需要还一些书，再借一些新的。\nA: 听起来不错。我可以和你一起去吗？\nB: 当然可以！我们一起去吧。",
            duration=150,
            category="daily",
            difficulty="easy",
            exercise_type="dictation",
            exercises=json.dumps({
                "blanks": [
                    {"index": 0, "answer": "morning", "context": "Good ___ ! How are you today?"},
                    {"index": 1, "answer": "great", "context": "I'm doing ___, thank you!"},
                    {"index": 2, "answer": "library", "context": "Are you going to the ___ today?"},
                    {"index": 3, "answer": "together", "context": "Let's go ___."}
                ]
            })
        ),
        ListeningMaterial(
            title="Shopping at the Store",
            description="购物场景对话",
            audio_text="Customer: Excuse me, how much is this sweater?\nClerk: It's $49.99, but it's on sale today for 20% off.\nCustomer: That's a good deal! Do you have it in blue?\nClerk: Let me check... Yes, we have it in blue, size medium and large.\nCustomer: I'll take the medium blue one, please.\nClerk: Great choice! Will that be cash or card?",
            audio_translation="顾客：打扰一下，这件毛衣多少钱？\n店员：49.99美元，但今天打八折。\n顾客：真划算！有蓝色的吗？\n店员：让我看看...有的，蓝色有中号和大号。\n顾客：请给我蓝色中号的。\n店员：好选择！现金还是刷卡？",
            duration=195,
            category="daily",
            difficulty="easy",
            exercise_type="choice",
            exercises=json.dumps({
                "questions": [
                    {"question": "How much is the sweater originally?", "options": ["$39.99", "$49.99", "$59.99", "$29.99"], "answer": 1},
                    {"question": "What discount is offered?", "options": ["10% off", "15% off", "20% off", "25% off"], "answer": 2},
                    {"question": "What color does the customer want?", "options": ["Red", "Blue", "Green", "Black"], "answer": 1}
                ]
            })
        ),
        ListeningMaterial(
            title="University Lecture",
            description="大学讲座开场，学术英语听力",
            audio_text="Good afternoon, everyone. Welcome to today's lecture on Introduction to Artificial Intelligence. I'm Professor Johnson, and I'll be your instructor for this course. Before we begin, I'd like to give you an overview of what we'll be covering this semester.",
            audio_translation="大家下午好。欢迎来到今天的人工智能导论讲座。我是约翰逊教授，将担任这门课的讲师。在开始之前，我想给大家概述一下本学期的内容。",
            duration=240,
            category="academic",
            difficulty="medium",
            exercise_type="dictation",
            exercises=json.dumps({
                "blanks": [
                    {"index": 0, "answer": "lecture", "context": "Welcome to today's ___ on Introduction to AI"},
                    {"index": 1, "answer": "instructor", "context": "I'll be your ___ for this course"},
                    {"index": 2, "answer": "semester", "context": "what we'll be covering this ___"}
                ]
            })
        ),
        ListeningMaterial(
            title="Business Meeting",
            description="商务会议场景，职场英语",
            audio_text="Manager: Let's begin our quarterly review meeting. First, I'd like to hear the sales report from the marketing team.\nSarah: Thank you. Our sales increased by 15% compared to last quarter. The new product launch was very successful.",
            audio_translation="经理：让我们开始季度总结会议。首先，我想听听市场团队的销售报告。\n莎拉：谢谢。与上季度相比，我们的销售额增长了15%。新产品发布非常成功。",
            duration=210,
            category="business",
            difficulty="medium",
            exercise_type="choice",
            exercises=json.dumps({
                "questions": [
                    {"question": "What type of meeting is this?", "options": ["Annual meeting", "Quarterly review", "Weekly standup", "Product launch"], "answer": 1},
                    {"question": "How much did sales increase?", "options": ["10%", "15%", "20%", "25%"], "answer": 1}
                ]
            })
        )
    ]
    
    for m in materials:
        db.add(m)
    print("Added 4 listening materials")

# 添加阅读文章
if db.query(ReadingArticle).count() == 0:
    articles = [
        ReadingArticle(
            title="The Future of Artificial Intelligence",
            summary="Exploring how AI is reshaping our world and what it means for humanity...",
            content=json.dumps([
                "Artificial Intelligence (AI) has emerged as one of the most transformative technologies of our time. From self-driving cars to virtual assistants, AI is rapidly becoming an integral part of our daily lives.",
                "At its core, AI refers to machines or software that can perform tasks that typically require human intelligence. These tasks include learning, reasoning, problem-solving, perception, and language understanding.",
                "One of the most significant developments in AI is deep learning, a subset of machine learning that uses neural networks with multiple layers. These networks can learn complex patterns from vast amounts of data.",
                "However, the rise of AI also raises important ethical and societal questions. Concerns about job displacement, privacy, bias in algorithms, and the potential for autonomous weapons have sparked intense debates.",
                "Looking ahead, experts predict that AI will continue to evolve and integrate into more aspects of our lives. While the technology offers tremendous opportunities, it also requires careful governance."
            ]),
            translation=json.dumps([
                "人工智能（AI）已成为我们这个时代最具变革性的技术之一。从自动驾驶汽车到虚拟助手，AI正迅速成为我们日常生活中不可或缺的一部分。",
                "从本质上讲，AI是指能够执行通常需要人类智能的任务的机器或软件。这些任务包括学习、推理、解决问题、感知和语言理解。",
                "人工智能最重要的发展之一是深度学习，这是机器学习的一个子集，使用多层神经网络。这些网络可以从大量数据中学习复杂的模式。",
                "然而，人工智能的兴起也引发了重要的伦理和社会问题。关于就业岗位流失、隐私、算法偏见和自主武器潜力的担忧引发了激烈的辩论。",
                "展望未来，专家预测AI将继续发展并融入我们生活的更多方面。虽然这项技术提供了巨大的机会，但也需要谨慎的治理。"
            ]),
            category="technology",
            difficulty="medium",
            exercise_type="comprehension",
            questions=json.dumps([
                {
                    "text": "What is NOT mentioned as a task that AI can perform?",
                    "options": [
                        {"key": "A", "text": "Learning and reasoning"},
                        {"key": "B", "text": "Problem-solving"},
                        {"key": "C", "text": "Emotional understanding"},
                        {"key": "D", "text": "Language understanding"}
                    ],
                    "answer": "C",
                    "explanation": "The passage mentions AI can perform learning, reasoning, problem-solving, perception, and language understanding, but not emotional understanding."
                },
                {
                    "text": "What is deep learning based on?",
                    "options": [
                        {"key": "A", "text": "Simple algorithms"},
                        {"key": "B", "text": "Single-layer networks"},
                        {"key": "C", "text": "Neural networks with multiple layers"},
                        {"key": "D", "text": "Traditional programming"}
                    ],
                    "answer": "C",
                    "explanation": "The passage states that deep learning uses neural networks with multiple layers."
                }
            ]),
            word_count=350,
            read_time=8
        ),
        ReadingArticle(
            title="Climate Change and Global Action",
            summary="Understanding the urgent need for collective action on climate change...",
            content=json.dumps([
                "Climate change is one of the most pressing challenges facing humanity today. The evidence is overwhelming: global temperatures are rising, ice caps are melting, sea levels are increasing.",
                "Scientists attribute these changes primarily to human activities, particularly the burning of fossil fuels, which releases greenhouse gases into the atmosphere.",
                "The consequences of climate change are far-reaching. Rising temperatures threaten agriculture, biodiversity, and human health. Coastal communities face the risk of flooding.",
                "Addressing climate change requires coordinated global action. The Paris Agreement, signed by nearly 200 countries, aims to limit global warming to 1.5 degrees Celsius.",
                "Individuals can also make a difference by adopting sustainable practices such as reducing energy consumption, using public transportation, and supporting renewable energy sources."
            ]),
            translation=json.dumps([
                "气候变化是当今人类面临的最紧迫的挑战之一。证据是压倒性的：全球气温正在上升，冰盖正在融化，海平面正在上升。",
                "科学家将这些变化主要归因于人类活动，特别是燃烧化石燃料，这会向大气中释放温室气体。",
                "气候变化的后果是深远的。气温上升威胁着农业、生物多样性和人类健康。沿海社区面临洪水风险。",
                "应对气候变化需要协调一致的全球行动。近200个国家签署的《巴黎协定》旨在将全球变暖限制在1.5摄氏度。",
                "个人也可以通过采用可持续做法来发挥作用，如减少能源消耗、使用公共交通和支持可再生能源。"
            ]),
            category="nature",
            difficulty="hard",
            exercise_type="comprehension",
            questions=json.dumps([
                {
                    "text": "What is the main cause of climate change according to the passage?",
                    "options": [
                        {"key": "A", "text": "Natural cycles"},
                        {"key": "B", "text": "Human activities"},
                        {"key": "C", "text": "Solar radiation"},
                        {"key": "D", "text": "Volcanic eruptions"}
                    ],
                    "answer": "B",
                    "explanation": "The passage states that scientists attribute climate change primarily to human activities."
                },
                {
                    "text": "What is the goal of the Paris Agreement?",
                    "options": [
                        {"key": "A", "text": "Limit warming to 2 degrees"},
                        {"key": "B", "text": "Limit warming to 1.5 degrees"},
                        {"key": "C", "text": "Eliminate all emissions"},
                        {"key": "D", "text": "Stop using fossil fuels"}
                    ],
                    "answer": "B",
                    "explanation": "The passage states the Paris Agreement aims to limit global warming to 1.5 degrees Celsius."
                }
            ]),
            word_count=320,
            read_time=7
        )
    ]
    
    for a in articles:
        db.add(a)
    print("Added 2 reading articles")

# 添加口语情景
if db.query(SpeakingScenario).count() == 0:
    scenarios = [
        SpeakingScenario(
            name="Restaurant Ordering",
            description="Order food at a Western restaurant",
            emoji="🍽️",
            category="daily",
            difficulty="easy",
            user_role="Customer",
            ai_role="Waiter",
            dialogue_script=json.dumps([
                {"role": "ai", "text": "Good evening! Welcome to our restaurant. Do you have a reservation?"},
                {"role": "user", "text": "Yes, I have a reservation for two under the name Smith."},
                {"role": "ai", "text": "Certainly! Please follow me to your table. Here's the menu."},
                {"role": "user", "text": "Thank you. What do you recommend?"},
                {"role": "ai", "text": "Our chef's special today is grilled salmon with vegetables."},
                {"role": "user", "text": "That sounds delicious. I'll have the salmon, please."}
            ])
        ),
        SpeakingScenario(
            name="Hotel Check-in",
            description="Check in at a hotel front desk",
            emoji="🏨",
            category="travel",
            difficulty="medium",
            user_role="Guest",
            ai_role="Receptionist",
            dialogue_script=json.dumps([
                {"role": "ai", "text": "Good afternoon. Welcome to Grand Hotel. How may I help you?"},
                {"role": "user", "text": "Hi, I have a reservation under the name Johnson."},
                {"role": "ai", "text": "Let me check... Yes, a double room for three nights, correct?"},
                {"role": "user", "text": "That's right. Is breakfast included?"},
                {"role": "ai", "text": "Yes, breakfast is served from 7 to 10 AM. May I have your ID?"},
                {"role": "user", "text": "Here you go. Is there WiFi in the room?"},
                {"role": "ai", "text": "Yes, free WiFi is available. Here's your room key. Room 508."}
            ])
        ),
        SpeakingScenario(
            name="Job Interview",
            description="Attend an English job interview",
            emoji="💼",
            category="business",
            difficulty="hard",
            user_role="Applicant",
            ai_role="Interviewer",
            dialogue_script=json.dumps([
                {"role": "ai", "text": "Good morning. Please have a seat. Tell me about yourself."},
                {"role": "user", "text": "Thank you. I'm a recent graduate with a degree in Computer Science."},
                {"role": "ai", "text": "Great. What attracted you to this position?"},
                {"role": "user", "text": "I'm passionate about software development, and your company is innovative."},
                {"role": "ai", "text": "What would you say is your greatest strength?"},
                {"role": "user", "text": "I'm a quick learner and work well in team environments."}
            ])
        ),
        SpeakingScenario(
            name="Asking for Directions",
            description="Ask a stranger for directions",
            emoji="🗺️",
            category="daily",
            difficulty="easy",
            user_role="Tourist",
            ai_role="Local",
            dialogue_script=json.dumps([
                {"role": "user", "text": "Excuse me, could you help me? I'm looking for the subway station."},
                {"role": "ai", "text": "Sure! Go straight for two blocks, then turn right at the traffic light."},
                {"role": "user", "text": "Turn right at the traffic light. Got it. How far is it?"},
                {"role": "ai", "text": "It's about a 5-minute walk. You'll see a big sign that says Metro."},
                {"role": "user", "text": "Thank you so much for your help!"},
                {"role": "ai", "text": "You're welcome. Have a nice day!"}
            ])
        )
    ]
    
    for s in scenarios:
        db.add(s)
    print("Added 4 speaking scenarios")

# 添加跟读句子
if db.query(SpeakingSentence).count() == 0:
    sentences = [
        SpeakingSentence(english="Could you please tell me how to get to the nearest subway station?", chinese="请问您能告诉我怎么去最近的地铁站吗？", category="daily", difficulty="easy"),
        SpeakingSentence(english="I would like to make a reservation for two people at 7 pm.", chinese="我想预订晚上7点两个人的位置。", category="daily", difficulty="easy"),
        SpeakingSentence(english="The weather forecast says it will be sunny tomorrow.", chinese="天气预报说明天是晴天。", category="daily", difficulty="easy"),
        SpeakingSentence(english="I'm sorry, but I don't quite understand what you mean.", chinese="抱歉，我不太明白你的意思。", category="daily", difficulty="easy"),
        SpeakingSentence(english="Would you mind if I opened the window? It's a bit stuffy in here.", chinese="你介意我开窗户吗？这里有点闷。", category="daily", difficulty="medium"),
        SpeakingSentence(english="I've been working on this project for the past three months.", chinese="我在这个项目上已经工作了三个月了。", category="business", difficulty="medium"),
        SpeakingSentence(english="The quarterly report shows a significant increase in revenue.", chinese="季度报告显示收入显著增长。", category="business", difficulty="medium"),
        SpeakingSentence(english="We need to schedule a meeting to discuss the marketing strategy.", chinese="我们需要安排一个会议讨论营销策略。", category="business", difficulty="medium"),
        SpeakingSentence(english="The research findings suggest a strong correlation between exercise and mental health.", chinese="研究结果表明运动和心理健康之间存在很强的相关性。", category="academic", difficulty="hard"),
        SpeakingSentence(english="According to the latest study, climate change is accelerating at an unprecedented rate.", chinese="根据最新研究，气候变化正以前所未有的速度加剧。", category="academic", difficulty="hard")
    ]
    
    for s in sentences:
        db.add(s)
    print("Added 10 speaking sentences")

db.commit()
db.close()
print("\nInitial data added successfully!")
