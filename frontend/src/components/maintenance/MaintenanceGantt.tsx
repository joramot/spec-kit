import { useMemo } from 'react'
import { Gantt, Task, ViewMode } from 'gantt-task-react'
import 'gantt-task-react/dist/index.css'
import type { ScheduleEntry } from '@/hooks/useMaintenancePlans'

interface Props {
  entries: ScheduleEntry[]
  onSelectWO?: (woId: string) => void
}

export function MaintenanceGantt({ entries, onSelectWO }: Props) {
  const tasks: Task[] = useMemo(
    () =>
      entries
        .filter((e) => e.due_date)
        .map((e) => {
          const due = new Date(e.due_date!)
          const start = new Date(due)
          start.setDate(start.getDate() - 1) // 1-day bar
          return {
            id: e.id,
            name: `[${e.asset_tag}] ${e.title}`,
            start,
            end: due,
            type: 'task',
            progress: e.status === 'completed' ? 100 : e.status === 'generated' ? 50 : 0,
            styles: {
              backgroundColor:
                e.status === 'completed'
                  ? '#22c55e'
                  : e.status === 'generated'
                  ? '#f59e0b'
                  : '#3b82f6',
            },
          } satisfies Task
        }),
    [entries],
  )

  if (tasks.length === 0) {
    return (
      <div className="flex h-32 items-center justify-center text-gray-400">
        No hay mantenimientos programados en este período.
      </div>
    )
  }

  return (
    <Gantt
      tasks={tasks}
      viewMode={ViewMode.Month}
      onSelect={(task) => {
        const entry = entries.find((e) => e.id === task.id)
        if (entry?.work_order_id && onSelectWO) {
          onSelectWO(entry.work_order_id)
        }
      }}
      listCellWidth="180px"
      columnWidth={60}
    />
  )
}
