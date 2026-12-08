// Build in Public 路线图的单一数据源（single source of truth）。
// 消费方：components/BlackDogBlock.astro（首页旗舰区块）与 pages/roadmap.astro。
//
// 诚实性约束（AGENTS.md 战略边界）：
// - titleZh 是候选文章标题，不是已发布文章；status 只在真实文章发布时翻转
//   （postSlug 指向真实存在的 /posts/<slug>/ 页面时才允许 published/completed）。
// - 不虚构 BlackDog.ai 的源码路径、Release 或已完成功能。

export type SprintStatus = 'planned' | 'in-progress' | 'published' | 'completed';

export interface SprintEntry {
  id: string;
  /** 展示编号：'00'…'07'，收尾为 'FIN' */
  no: string;
  nameEn: string;
  /** 候选文章标题（未发布） */
  titleZh: string;
  /** 一句话主题范围 */
  focus: string;
  status: SprintStatus;
  /** 仅当对应文章已发布时设置 → /posts/<slug>/ */
  postSlug?: string;
}

export interface Season {
  id: string;
  no: string;
  titleEn: string;
  titleZh: string;
  summary: string;
  sprints: SprintEntry[];
}

export interface FutureSeason {
  no: string;
  titleEn: string;
}

export const BLACKDOG = {
  name: 'BlackDog.ai',
  repo: 'https://github.com/shuheng-mo/blackdog.ai',
  tagline: 'A Lifelong Exploration of Artificial Intelligence.',
  descriptionZh:
    '一个持续演进的个人 AI 系统与开放工程实验室。通过 AIE101，公开探索从 Chat、Agent Harness 到 AI Infrastructure 与模型研究的全过程。',
} as const;

export const CURRENT_SEASON: Season = {
  id: 'season-01',
  no: '01',
  titleEn: 'From Chat to Agent',
  titleZh: '从对话到行动：一个 AI 原生系统的公开构建之旅',
  summary:
    '用一个真实、持续演进的系统（BlackDog.ai），探索如何让语言模型从生成答案走向可靠地完成任务。读者不需要使用这个产品，也能从每一期中获得可迁移的 AI Engineering 知识。',
  sprints: [
    {
      id: 'sprint-0',
      no: '00',
      nameEn: 'Strategic Reset',
      titleZh: '2026 年，我决定公开从零构建一个 AI Agent 平台',
      focus: '项目愿景；从 Chatbot 到 Agent-Native System；BlackDog.ai 与 AIE101 的关系；工程路线与研究原则。',
      status: 'planned',
    },
    {
      id: 'sprint-1',
      no: '01',
      nameEn: 'From Chat Completion to Chat Runtime',
      titleZh: '用户点击发送之后，一个 AI 系统究竟做了什么？',
      focus: '模型接口；消息结构；流式生成；Token、延迟与 Trace；最小可用 Chat 系统。',
      status: 'planned',
    },
    {
      id: 'sprint-2',
      no: '02',
      nameEn: 'Agent Loop & Harness',
      titleZh: '为什么同一个模型，换一个 Harness 就可能表现完全不同？',
      focus: 'Agent Loop；工具调用；Observation；有界执行；Harness 对照实验。',
      status: 'planned',
    },
    {
      id: 'sprint-3',
      no: '03',
      nameEn: 'Context Engineering',
      titleZh: 'Agent 为什么工作得越久，越容易忘记自己的目标？',
      focus: '上下文预算；历史压缩；外部状态；渐进式披露；成本与缓存策略。',
      status: 'planned',
    },
    {
      id: 'sprint-4',
      no: '04',
      nameEn: 'Tools, Skills & MCP',
      titleZh: '给 Agent 一百个工具，为什么反而可能让它更笨？',
      focus: '工具注册；工具发现与选择；Skills；MCP；工具权限与错误恢复。',
      status: 'planned',
    },
    {
      id: 'sprint-5',
      no: '05',
      nameEn: 'From Agent to Work',
      titleZh: 'Chat 和 Work 模式，底层的区别到底是什么？',
      focus: '长任务；持久化执行；Checkpoint；人工审批；中断与恢复；Artifact 交付。',
      status: 'planned',
    },
    {
      id: 'sprint-6',
      no: '06',
      nameEn: 'Retrieval & Memory',
      titleZh: 'Agent 时代，我们到底还需不需要 RAG？',
      focus: '知识检索；混合检索；文件与引用；跨会话记忆；记忆评测。',
      status: 'planned',
    },
    {
      id: 'sprint-7',
      no: '07',
      nameEn: 'Evaluating Reliable Agents',
      titleZh: 'Agent 的成功率为什么不是一个可靠的单一指标？',
      focus: '任务结果评测；轨迹评测；Benchmark；统计方法；回归验证；失败归因。评测与可观测性贯穿全季。',
      status: 'planned',
    },
    {
      id: 'finale',
      no: 'FIN',
      nameEn: 'BlackDog.ai Alpha',
      titleZh: '一个人从零构建 AI Agent 平台，最终交出怎样的答卷？',
      focus: '端到端工程交付；真实使用；受限用户测试；可靠性验证；Alpha Release；第一季完整研究复盘。',
      status: 'planned',
    },
  ],
};

// 仅作未来方向展示——无日期、无功能承诺，选题随行业与实验调整。
export const FUTURE_SEASONS: FutureSeason[] = [
  { no: '02', titleEn: 'Reliable AI Systems' },
  { no: '03', titleEn: 'AI Infrastructure & Inference' },
  { no: '04+', titleEn: 'Model Engineering & Fundamental Research' },
  { no: '长期', titleEn: 'Personal AI & Digital Self' },
];

export const STATUS_LABEL: Record<SprintStatus, string> = {
  planned: 'Planned',
  'in-progress': 'In Progress',
  published: 'Published',
  completed: 'Completed',
};

/** 「真实进度」行：第一个未完成的 Sprint。派生值，不另写字面量。 */
export const currentSprint = (season: Season): SprintEntry =>
  season.sprints.find((s) => s.status !== 'completed') ?? season.sprints[season.sprints.length - 1];
