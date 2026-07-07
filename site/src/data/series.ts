// 系列注册：定义每个系列的展示名 / 拉丁行 / 排序。
// 文章 frontmatter 的 `series` 字段匹配这里的 `key`。
// 无 `series` 的文章（如发刊词）归入"创刊"组，置顶。
// 只注册已存在的系列（YAGNI）；未注册的系列由分组工具用名字兜底，排在已注册之后。

export const MANIFESTO_GROUP_KEY = '__manifesto__';

export interface SeriesDef {
  key: string;
  label: string;
  latin: string;
  order: number;
}

export const SERIES: SeriesDef[] = [
  { key: MANIFESTO_GROUP_KEY, label: '创刊', latin: 'Manifesto', order: 0 },
  // 预留（有文章时注册）：AI 工程主线、C++ 高性能 101 …
];
