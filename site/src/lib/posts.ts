import { getCollection, type CollectionEntry } from 'astro:content';
import { SERIES, MANIFESTO_GROUP_KEY, type SeriesDef } from '../data/series';

export interface SeriesGroupData extends SeriesDef {
  posts: CollectionEntry<'posts'>[];
}

// 读取已发布文章，按系列分组：
//  - 系列排序按注册 `order`；未注册的系列用名字兜底，排在已注册之后。
//  - 组内排序：有 `issue` 按升序（#0, #1, …）；否则按日期降序。
export async function getPostsBySeries(): Promise<SeriesGroupData[]> {
  const posts = await getCollection('posts', ({ data }) => !data.draft);
  const groups = new Map<string, SeriesGroupData>();

  const defFor = (key: string): SeriesDef => {
    const found = SERIES.find((s) => s.key === key);
    if (found) return found;
    return { key, label: key, latin: '', order: 100 + groups.size };
  };

  for (const post of posts) {
    const key = post.data.series ?? MANIFESTO_GROUP_KEY;
    if (!groups.has(key)) groups.set(key, { ...defFor(key), posts: [] });
    groups.get(key)!.posts.push(post);
  }

  for (const g of groups.values()) {
    g.posts.sort((a, b) => {
      const ai = a.data.issue;
      const bi = b.data.issue;
      if (ai !== undefined && bi !== undefined) return ai - bi;
      if (ai !== undefined) return -1;
      if (bi !== undefined) return 1;
      return b.data.date.getTime() - a.data.date.getTime();
    });
  }

  return Array.from(groups.values()).sort((a, b) => a.order - b.order);
}
