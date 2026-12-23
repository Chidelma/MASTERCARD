import type { TaskInput } from '/models/TaskInput.ts'

export type Task = TaskInput & {
  id: number
  deleted: boolean
}
