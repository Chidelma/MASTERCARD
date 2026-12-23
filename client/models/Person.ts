import type { PersonDraft } from '/models/PersonDraft.ts'

export type Person = PersonDraft & {
  id: number
}
