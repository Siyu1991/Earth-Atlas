# 自然任务与社区活动领域说明

## 领域边界

- `missions`：自然任务/保护行动主数据，负责分类、地域、周期、总体进度及统计缓存。
- `user_missions`：用户参与关系与个人进度，同一用户和任务只能存在一条记录。
- `community_events`：线上/线下活动主数据，负责时间、地点、容量、费用、适合人群和报名状态。
- `community_organizations`：主办机构及认证信息。
- `event_schedule_items`：活动流程节点。
- `event_highlights`：活动亮点。
- `event_registrations`：报名、候补、取消和签到状态。
- `event_favorites`：用户活动收藏关系。
- `event_inquiries`：用户咨询及后台回复。

## 核心状态

自然任务：`draft → upcoming → active → completed → archived`。

用户任务：`joined → completed`，退出后为 `withdrawn`；重新加入会恢复为 `joined`。

社区活动：`draft → published → finished`，取消后为 `cancelled`。

活动报名：`registered / waitlisted / cancelled / checked_in`。

## 一致性规则

- 用户加入任务和活动报名使用唯一约束保证幂等。
- 报名时锁定活动行，避免高并发突破容量。
- 任务完成奖励只在“未完成 → 已完成”的首次状态迁移时发放，避免重复增加 XP。
- 任务参与人数、记录数以及活动报名数、收藏数是查询缓存；关系表仍是审计与重算依据。
- 有参与数据的任务执行归档，有报名数据的活动执行取消，不做物理删除。

## 数据库迁移

迁移文件：`backend/alembic/versions/j0e1f2a3b4c5_expand_nature_programs.py`。

执行前先备份目标库并确认当前版本为 `i9d0e1f2a3b4`，再在目标环境运行：

```bash
alembic upgrade j0e1f2a3b4c5
```

本次开发没有自动对远程数据库执行迁移。
