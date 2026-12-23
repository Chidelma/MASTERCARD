import type { DialogClose } from '/models/DialogClose.ts'
import type { FieldChange } from '/models/FieldChange.ts'
import type { Person } from '/models/Person.ts'
import type { PersonDraft } from '/models/PersonDraft.ts'
import type { Problem } from '/models/Problem.ts'
import type { RowSelection } from '/models/RowSelection.ts'
import type { Task } from '/models/Task.ts'
import type { TaskDraft } from '/models/TaskDraft.ts'
import type { TaskInput } from '/models/TaskInput.ts'
import type { TaskRow } from '/models/TaskRow.ts'

@Service
export default class BoardService {
  private static readonly DATE_LENGTH = 10
  private static readonly NO_DATE = 'No date'
  private static readonly USER_NUMBER = /^0*[1-9]\d*$/
  private static readonly NUMBER_NEEDED = 'Write your user number, for example 12.'
  private static readonly NO_TASK: TaskDraft = { name: '', description: '', due_date: '' }
  private static readonly NO_PERSON: PersonDraft = { first_name: '', last_name: '', home_address: '' }

  @Needs
  readonly taskClient!: TaskClient

  private tasks: Task[] = []
  private busy = false
  rows: TaskRow[] = []
  selected: string[] = []
  caller = ''
  number = ''
  person: PersonDraft = { ...BoardService.NO_PERSON }
  draft: TaskDraft = { ...BoardService.NO_TASK }
  day = ''
  problem = ''
  notice = ''

  writeNumber(event: FieldChange): void {
    this.number = event.detail.value
  }

  writePerson(event: FieldChange): void {
    this.person = { ...this.person, [event.detail.name]: event.detail.value }
  }

  write(event: FieldChange): void {
    this.draft = { ...this.draft, [event.detail.name]: event.detail.value }
    this.day = this.dayOf(this.draft.due_date)
  }

  choose(event: RowSelection): void {
    const chosen = this.tasks.filter((task) => event.detail.selected.includes(String(task.id)))
    this.clear()
    chosen.forEach((task) => this.edit(task))
  }

  clear(): void {
    this.selected = []
    this.show({ ...BoardService.NO_TASK })
    this.problem = ''
    this.notice = ''
  }

  leave(): void {
    this.clear()
    this.caller = ''
    this.number = ''
    this.fill([])
  }

  async enter(): Promise<void> {
    await this.report(async () => this.open(this.requireNumber(this.number.trim())))
  }

  async join(): Promise<void> {
    await this.report(async () => {
      const { id } = await this.taskClient.join(this.person) as Person
      await this.open(String(id))
      this.person = { ...BoardService.NO_PERSON }
      this.notice = `You are user ${id}. Keep this number to open your tasks again.`
    })
  }

  async add(): Promise<void> {
    await this.finish(`"${this.draft.name}" is on your list.`, async () => {
      await this.taskClient.add(this.input(), this.caller)
    })
  }

  async change(): Promise<void> {
    await this.finish(`"${this.draft.name}" is saved.`, async () => {
      await Promise.all(this.selected.map((id) => this.taskClient.change(id, this.input(), this.caller)))
    })
  }

  async remove(event: DialogClose): Promise<void> {
    const confirmed = this.selected.filter(() => event.detail.reason === 'action')
    await Promise.all(confirmed.map((id) => this.finish('The task is deleted.', async () => this.taskClient.remove(id, this.caller))))
  }

  private async open(caller: string): Promise<void> {
    this.fill(await this.taskClient.list(caller) as Task[])
    this.caller = caller
  }

  private requireNumber(text: string): string {
    if (!BoardService.USER_NUMBER.test(text)) throw new Error(BoardService.NUMBER_NEEDED)
    return text
  }

  private edit(task: Task): void {
    this.selected = [String(task.id)]
    this.show({ name: task.name, description: task.description, due_date: task.due_date ?? '' })
  }

  private show(draft: TaskDraft): void {
    this.draft = draft
    this.day = this.dayOf(draft.due_date)
  }

  private input(): TaskInput {
    return { ...this.draft, due_date: this.draft.due_date || null }
  }

  private dayOf(date: string): string {
    return date.slice(0, BoardService.DATE_LENGTH)
  }

  private fill(tasks: Task[]): void {
    this.tasks = tasks
    this.rows = tasks.map((task) => this.row(task))
  }

  private row(task: Task): TaskRow {
    return { id: String(task.id), name: task.name, description: task.description, due: this.dayOf(task.due_date ?? BoardService.NO_DATE) }
  }

  private async finish(notice: string, action: () => Promise<void>): Promise<void> {
    await this.report(async () => {
      await action()
      await this.open(this.caller)
      this.clear()
      this.notice = notice
    })
  }

  private async report(action: () => Promise<void>): Promise<void> {
    const allowed = [action].filter(() => !this.busy)
    await Promise.all(allowed.map((next) => this.run(next)))
  }

  private async run(action: () => Promise<void>): Promise<void> {
    this.busy = true
    this.problem = ''
    this.notice = ''
    try {
      await action()
    } catch (error) {
      const { detail } = { detail: (error as Error).message, ...Behaviors.errorBody<Problem>(error) }
      this.problem = detail
    } finally {
      this.busy = false
    }
  }
}
