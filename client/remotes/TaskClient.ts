import type { Person } from '/models/Person.ts'
import type { PersonDraft } from '/models/PersonDraft.ts'
import type { Task } from '/models/Task.ts'
import type { TaskInput } from '/models/TaskInput.ts'

@HTTPClient
export default class TaskClient {
  @PostRequest("/users")
  async join(@RequestBody person: PersonDraft): Promise<Person | void> {}

  @GetRequest("/tasks")
  async list(@RequestHeader("RISKRECON-USER-ID") caller: string): Promise<Task[] | void> {}

  @PostRequest("/tasks")
  async add(@RequestBody task: TaskInput, @RequestHeader("RISKRECON-USER-ID") caller: string): Promise<Task | void> {}

  @PutRequest("/tasks/{id}")
  async change(@PathVariable("id") id: string, @RequestBody task: TaskInput, @RequestHeader("RISKRECON-USER-ID") caller: string): Promise<Task | void> {}

  @DeleteRequest("/tasks/{id}")
  async remove(@PathVariable("id") id: string, @RequestHeader("RISKRECON-USER-ID") caller: string): Promise<void> {}
}
