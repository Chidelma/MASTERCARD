import { expect, type Page, test } from '@playwright/test'

const row = (page: Page, name: string) => page.getByRole('row').filter({ hasText: name })
const field = (page: Page, name: string) => page.getByRole('textbox', { name, exact: true })

const join = async (page: Page) => {
  await page.goto('/')
  await field(page, 'First name').fill('Ada')
  await field(page, 'Last name').fill('Smith')
  await field(page, 'Home address').fill('1 Main St.')
  await page.getByRole('button', { name: 'Make user' }).click()
  await expect(page.getByText('You have no tasks. Add the first one.')).toBeVisible()
  return await page.locator('.user__now strong').innerText()
}

const useTheList = async (page: Page, size: string) => {
  const problems: string[] = []
  page.on('pageerror', (error) => problems.push(error.message))
  const user = await join(page)

  await field(page, 'Task').fill('Call <b>the bank</b>')
  await field(page, 'Description').fill('Ask about the card')
  await page.getByLabel('Due date').fill('2030-01-02')
  await page.getByRole('button', { name: 'Add task' }).click()
  await expect(row(page, 'Call <b>the bank</b>')).toContainText('2030-01-02')
  await expect(field(page, 'Task')).toHaveValue('')
  await expect(page.getByLabel('Due date')).toHaveValue('')
  await field(page, 'Task').fill('Write a letter')
  await field(page, 'Description').fill('To the school')
  await page.getByRole('button', { name: 'Add task' }).click()
  await expect(row(page, 'Write a letter')).toContainText('No date')
  await page.screenshot({ path: `dist/screenshots/list-${size}.png`, fullPage: true, animations: 'disabled' })

  await row(page, 'Write a letter').getByRole('radio').check()
  await expect(field(page, 'Task')).toHaveValue('Write a letter')
  await field(page, 'Task').fill('Send a letter')
  await page.screenshot({ path: `dist/screenshots/change-${size}.png`, fullPage: true, animations: 'disabled' })
  await page.getByRole('button', { name: 'Save changes' }).click()
  await expect(row(page, 'Send a letter')).toBeVisible()
  await expect(row(page, 'Write a letter')).toHaveCount(0)

  await row(page, 'Send a letter').getByRole('radio').check()
  await page.getByRole('button', { name: 'Delete' }).click()
  await page.getByRole('alertdialog').getByRole('button', { name: 'Delete' }).click()
  await expect(row(page, 'Send a letter')).toHaveCount(0)

  await page.reload()
  await field(page, 'Your user number').fill(user)
  await page.getByRole('button', { name: 'Open', exact: true }).click()
  await expect(row(page, 'Call <b>the bank</b>')).toBeVisible()
  await expect(row(page, 'Send a letter')).toHaveCount(0)
  expect(problems).toEqual([])
}

test('adds, changes and deletes a task', async ({ page }) => {
  await useTheList(page, 'desktop')
})

test('does the same on a small screen', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await useTheList(page, 'phone')
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
})

test('shows a clear message and keeps the text', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await join(page)
  await field(page, 'Task').fill('Tea')
  await page.getByRole('button', { name: 'Add task' }).click()
  await expect(page.getByRole('alert')).toContainText('description')
  await expect(field(page, 'Task')).toHaveValue('Tea')
  await page.screenshot({ path: 'dist/screenshots/problem-phone.png', fullPage: true, animations: 'disabled' })
})

test('adds one task when the button is pressed twice', async ({ page }) => {
  await join(page)
  await page.route('**/tasks', async (route) => {
    await new Promise((done) => setTimeout(done, 300))
    await route.continue()
  })
  await field(page, 'Task').fill('Buy tea')
  await field(page, 'Description').fill('Green')
  await page.getByRole('button', { name: 'Add task' }).dblclick()
  await expect(page.getByText('"Buy tea" is on your list.')).toBeVisible()
  await expect(row(page, 'Buy tea')).toHaveCount(1)
})

test('asks for a user number in plain words', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('button', { name: 'Open', exact: true }).click()
  await expect(page.getByRole('alert')).toContainText('Write your user number, for example 12.')
})
