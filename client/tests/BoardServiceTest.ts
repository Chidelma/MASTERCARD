@Test(BoardTestSetup, {"partition":"tests"})
export default class BoardServiceTest {
  private static readonly LETTER = { id: 7, name: 'Letter', description: 'Write it', due_date: '2030-01-02T09:30:00', deleted: false }

  @Fake
  taskClient!: TaskClient

  async testShowsTheTasksOfTheUser(): Promise<void> {
    const board = await this.board([])
    Assert.equals('3', board.caller)
    Assert.equals([{ id: '7', name: 'Letter', description: 'Write it', due: '2030-01-02' }], board.rows)
    board.leave()
    Assert.equals(['', 0], [board.caller, board.rows.length])
  }

  async testMakesAUser(): Promise<void> {
    const calls: unknown[] = []
    const board = await this.board(calls)
    board.leave()
    board.writePerson({ detail: { name: 'first_name', value: 'Ada' } })
    await board.join()
    Assert.equals([['join', { first_name: 'Ada', last_name: '', home_address: '' }]], calls)
    Assert.equals('12', board.caller)
  }

  async testAddsTheWrittenTask(): Promise<void> {
    const calls: unknown[] = []
    const board = await this.board(calls)
    board.write({ detail: { name: 'name', value: 'Call' } })
    board.write({ detail: { name: 'description', value: 'The bank' } })
    await board.add()
    Assert.equals([['add', { name: 'Call', description: 'The bank', due_date: null }, '3']], calls)
    Assert.equals('"Call" is on your list.', board.notice)
    Assert.equals('', board.draft.name)
  }

  async testKeepsTheTimeOfADateThatDidNotChange(): Promise<void> {
    const calls: unknown[] = []
    const board = await this.board(calls)
    board.choose({ detail: { selected: ['7'] } })
    Assert.equals('2030-01-02', board.day)
    board.write({ detail: { name: 'name', value: 'Card' } })
    await board.change()
    Assert.equals([['change', '7', { name: 'Card', description: 'Write it', due_date: '2030-01-02T09:30:00' }, '3']], calls)
    Assert.equals([], board.selected)
  }

  async testDeletesOnlyAfterTheAnswer(): Promise<void> {
    const calls: unknown[] = []
    const board = await this.board(calls)
    board.choose({ detail: { selected: ['7'] } })
    await board.remove({ detail: { reason: 'cancel' } })
    Assert.equals([], calls)
    await board.remove({ detail: { reason: 'action' } })
    Assert.equals([['remove', '7', '3']], calls)
  }

  async testKeepsTheTextWhenTheServerRefuses(): Promise<void> {
    const board = await this.board([])
    this.taskClient.add = async () => { throw new Error('No name') }
    board.write({ detail: { name: 'description', value: 'The bank' } })
    await board.add()
    Assert.equals('No name', board.problem)
    Assert.equals('The bank', board.draft.description)
    board.clear()
    Assert.equals('', board.problem)
  }

  async testAddsATaskOnceWhenTheButtonIsPressedTwice(): Promise<void> {
    const calls: unknown[] = []
    const board = await this.board(calls)
    board.write({ detail: { name: 'name', value: 'Call' } })
    board.write({ detail: { name: 'description', value: 'The bank' } })
    await Promise.all([board.add(), board.add()])
    Assert.equals([['add', { name: 'Call', description: 'The bank', due_date: null }, '3']], calls)
    Assert.equals('"Call" is on your list.', board.notice)
    await board.add()
    Assert.equals(2, calls.length)
  }

  @ValueSource(["", "me", "0", "1.5"])
  async testAsksForAUserNumberInPlainWords(text: string): Promise<void> {
    const board = await this.board([])
    board.leave()
    board.writeNumber({ detail: { name: 'number', value: text } })
    await board.enter()
    Assert.equals(['Write your user number, for example 12.', ''], [board.problem, board.caller])
  }

  async testOpensTheTasksAfterAWrongNumber(): Promise<void> {
    const board = await this.board([])
    board.leave()
    await board.enter()
    board.writeNumber({ detail: { name: 'number', value: '3' } })
    await board.enter()
    Assert.equals(['', '3'], [board.problem, board.caller])
  }

  private async board(calls: unknown[]): Promise<BoardService> {
    this.taskClient = {
      join: async (person: PersonDraft) => { calls.push(['join', person]); return { ...person, id: 12 } },
      list: async () => [BoardServiceTest.LETTER],
      add: async (task: TaskInput, caller: string) => { calls.push(['add', task, caller]) },
      change: async (id: string, task: TaskInput, caller: string) => { calls.push(['change', id, task, caller]) },
      remove: async (id: string, caller: string) => { calls.push(['remove', id, caller]) },
    } as unknown as TaskClient
    const board = this.construct(BoardService)
    board.writeNumber({ detail: { name: 'number', value: ' 3 ' } })
    await board.enter()
    return board
  }
}
