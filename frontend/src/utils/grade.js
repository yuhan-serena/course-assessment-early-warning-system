/**
 * 成绩与等级：分项按「得分/满分」换算为百分制后再分档；无满分或满分无效时按百分制原始分处理。
 */

export function scoreToPercent(score, maxScore) {
  if (score === null || score === undefined) return null
  const s = Number(score)
  if (Number.isNaN(s)) return null
  if (maxScore != null && Number(maxScore) > 0) {
    return (s / Number(maxScore)) * 100
  }
  return s
}

export function scoreToGrade(score, maxScore) {
  const pct = scoreToPercent(score, maxScore)
  if (pct === null) return '-'
  if (pct >= 90) return 'A'
  if (pct >= 80) return 'B'
  if (pct >= 70) return 'C'
  if (pct >= 60) return 'D'
  return 'F'
}

export function getGradeTagType(score, maxScore) {
  const pct = scoreToPercent(score, maxScore)
  if (pct === null) return 'info'
  if (pct >= 90) return 'success'
  if (pct >= 80) return ''
  if (pct >= 70) return 'warning'
  if (pct >= 60) return 'warning'
  return 'danger'
}

/** 教师端表格「分数」列样式（与 GradeEntry 一致） */
export function getScoreClass(score, maxScore) {
  const pct = scoreToPercent(score, maxScore)
  if (pct === null) return ''
  if (pct < 60) return 'text-danger'
  if (pct >= 90) return 'text-success'
  return ''
}

/**
 * 计算课程加权总评的理论满分：Σ(max_score × weight/100)
 */
export function computeMaxTotalScore(assessmentItems) {
  if (!assessmentItems?.length) return null
  let sum = 0
  for (const item of assessmentItems) {
    const m = item.max_score != null ? Number(item.max_score) : 0
    const w = item.weight != null ? Number(item.weight) : 0
    if (!Number.isNaN(m) && !Number.isNaN(w)) {
      sum += m * (w / 100)
    }
  }
  return sum > 0 ? sum : null
}
