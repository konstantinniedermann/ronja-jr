// Der Albtraum (Levels 12 bis 14): vor 30 Sternen keine Spur davon, danach erst nach der Bestätigung «ab 18».
import { expect, test, type Page } from '@playwright/test'
import { aufrufe, beende, mitAttrappe } from './attrappe'
import { lausche, standVor, tippeInsLevel } from './menueweg'

const knopf = (page: Page, name: string | RegExp) => page.getByRole('button', { name, exact: true })
const level = (page: Page, id: number) => page.locator(`.schirm:not(.geht) [data-level="${id}"]`)
const gespeichert = (page: Page) =>
  page.evaluate(() => JSON.parse(localStorage.getItem('ronja')!).profile[0] as Record<string, unknown>)

const best = Object.fromEntries([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13].map((id) => [id, id * 100]))
/** Alles bis Level 11 geschafft, mit so vielen Sternen aus den gewerteten Levels; «ab 18» ist noch nicht bestätigt. */
function standMit(sterne: number) {
  const s = standVor(12, best)
  const p = s.profile[0]! as Partial<(typeof s.profile)[0]>
  delete p.ab18
  p.kapitel = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
  let zuviel = 33 - sterne
  for (let id = 11; id > 0 && zuviel > 0; id--) {
    p.stars![id] = [true, zuviel < 2, false]
    zuviel -= zuviel < 2 ? 1 : 2
  }
  return s
}

test.describe('Menüs', () => {
  let meldungen: string[]
  test.beforeEach(async ({ page }) => {
    meldungen = lausche(page)
    await mitAttrappe(page)
  })
  test.afterEach(() => expect(meldungen).toEqual([]))

  async function zurKarte(page: Page, stand: object) {
    await page.addInitScript((s) => {
      if (!localStorage.getItem('ronja')) localStorage.setItem('ronja', JSON.stringify(s))
    }, stand)
    await page.goto('./?test')
    await knopf(page, 'Spielen').click()
    await expect(page.getByRole('heading', { name: 'Heimweg' })).toBeVisible()
  }

  test('mit 29 Sternen deutet nichts auf ihn hin', async ({ page }) => {
    const geholt: string[] = []
    page.on('request', (r) => geholt.push(r.url()))
    await zurKarte(page, standMit(29))
    const spur = /Albtraum|Blutwald|Schlachtdorf|Höllenhaus|18/
    await expect(page.locator('.schirm:not(.geht)')).not.toContainText(spur)
    await expect(page.locator('.schirm:not(.geht) .wegwechsel button')).toHaveCount(1)
    for (const id of [12, 13, 14]) await expect(level(page, id)).toHaveCount(0)
    await knopf(page, 'Hinweg').click()
    await expect(page.locator('.schirm:not(.geht)')).not.toContainText(spur)
    await knopf(page, 'Bestenliste').click()
    await expect(page.getByRole('tab')).toHaveCount(12)
    await expect(page.locator('.schirm:not(.geht)')).not.toContainText(spur)
    expect(geholt.filter((u) => /_blut|kapitel_1[234]/.test(u))).toEqual([])
  })

  test('der 30. Stern weckt ihn, und das Resultat verrät es', async ({ page }) => {
    const stand = standMit(29)
    await zurKarte(page, stand)
    await level(page, 11).click()
    await expect.poll(() => aufrufe(page)).toContain('play 11')
    await beende(page, { level: 11 })
    await knopf(page, 'Weiter').click()
    await expect(page.getByRole('heading', { name: 'Endlich daheim!' })).toBeVisible()
    await expect(page.getByText('Etwas ist erwacht.')).toBeVisible()
    await knopf(page, 'Levelauswahl').click()
    await knopf(page, 'Albtraum').click()
    await expect(level(page, 12)).toHaveAccessibleName('Level 12, Blutwald, 0 von 3 Sternen')
    await expect(level(page, 13)).toHaveAccessibleName(/gesperrt/)
    await expect(level(page, 14)).toHaveAccessibleName(/gesperrt/)
    await level(page, 13).click({ force: true })
    await expect(page.getByText('Zuerst kommt: Blutwald')).toBeVisible()
  })

  for (const width of [568, 667, 844])
    test(`mit drei Wegen passt der Kopf der Karte auch in ${width} px`, async ({ page }) => {
      await page.setViewportSize({ width, height: width === 568 ? 320 : 380 })
      const stand = standMit(30)
      stand.profile[0]!.nick = 'Maximilian12'
      await zurKarte(page, stand)
      const kopf = page.locator('.schirm:not(.geht) .kopf')
      const ausserhalb = () =>
        kopf.evaluate(
          (el) =>
            [...el.querySelectorAll('button')].filter((k) => {
              const r = k.getBoundingClientRect()
              return r.left < 0 || r.right > innerWidth
            }).length,
        )
      expect(await ausserhalb()).toBe(0)
      await knopf(page, 'Albtraum').click()
      expect(await ausserhalb()).toBe(0)
    })

  test('erst nach «ab 18» geht es los, gefragt wird je Name einmal', async ({ page }) => {
    await zurKarte(page, standMit(30))
    await knopf(page, 'Albtraum').click()
    await level(page, 12).click()
    const frage = page.getByRole('dialog', { name: 'Ab 18 Jahren' })
    await expect(frage).toBeVisible()
    await knopf(page, 'Lieber nicht').click()
    await expect(frage).toHaveCount(0)
    expect(await gespeichert(page)).not.toHaveProperty('ab18')
    expect(await aufrufe(page)).not.toContain('play 12')
    await level(page, 12).click()
    await knopf(page, 'Ich bin 18, weiter').click()
    await expect(page.getByText('Ronja schläft ein.')).toBeVisible()
    await knopf(page, 'Weiter').click()
    await expect.poll(() => aufrufe(page)).toContain('play 12')
    expect(await gespeichert(page)).toMatchObject({ ab18: true })
    await page.keyboard.press('Escape')
    await knopf(page, 'Levelauswahl').click()
    await expect(page.getByRole('heading', { name: 'Wach auf!' })).toBeVisible()
    await level(page, 12).click()
    await expect.poll(async () => (await aufrufe(page)).filter((a) => a === 'play 12').length).toBe(2)
    await expect(frage).toHaveCount(0)
  })

  test('ein neuer Name sieht davon nichts, auch wenn zuletzt die Albtraum-Karte offen war', async ({
    page,
  }) => {
    await zurKarte(page, standMit(30))
    await knopf(page, 'Albtraum').click()
    await expect(page.getByRole('heading', { name: 'Wach auf!' })).toBeVisible()
    await knopf(page, /Spieler wechseln/).click()
    await knopf(page, 'Neuer Name').click()
    await page.locator('#spitzname').fill('Kind')
    await knopf(page, 'Fertig').click()
    await expect(page.getByRole('heading', { name: 'Wohin gehts?' })).toBeVisible()
    await expect(page.locator('.schirm:not(.geht)')).not.toContainText(/Albtraum|Blutwald|Wach auf/)
    await expect(level(page, 0)).toBeVisible()
  })

  test('ohne Herzen beginnt das Level von vorn statt am letzten Menschen', async ({ page }) => {
    await zurKarte(page, standVor(12, best))
    await knopf(page, 'Albtraum').click()
    await level(page, 12).click()
    await expect.poll(() => aufrufe(page)).toContain('play 12')
    await expect(page.locator('#app.spielt')).toBeVisible()
    await page.evaluate(() => window.__attrappe!.cb.onEmpty())
    await expect(page.getByRole('dialog', { name: 'Zerfetzt!' })).toBeVisible()
    await knopf(page, 'Von vorn').click()
    await expect.poll(async () => (await aufrufe(page)).filter((a) => a === 'play 12').length).toBe(2)
    expect(await aufrufe(page)).not.toContain('continueRun')
  })

  test('nach dem letzten Level wacht Ronja auf; eigene Reiter, Gesamt bleibt gleich', async ({ page }) => {
    await zurKarte(page, standVor(14, best))
    await knopf(page, 'Bestenliste').click()
    const ich = page.locator('.schirm:not(.geht) .rangliste .ich b')
    const vorher = await ich.textContent()
    await knopf(page, 'Zurück').last().click()
    await knopf(page, 'Albtraum').click()
    await level(page, 14).click()
    await expect.poll(() => aufrufe(page)).toContain('play 14')
    await expect(page.locator('#app.spielt')).toBeVisible()
    await beende(page, { level: 14 })
    await expect(page.getByText('Ronja schreckt hoch.')).toBeVisible()
    await knopf(page, 'Weiter').click()
    await expect(page.getByRole('heading', { name: 'Überlebt!' })).toBeVisible()
    await expect(page.getByText('Hera hat es nicht überlebt')).toBeVisible()
    await knopf(page, 'Bestenliste').click()
    await expect(page.getByRole('tab')).toHaveCount(15)
    await expect(page.getByRole('tab', { name: 'Höllenhaus' })).toHaveAttribute('aria-selected', 'true')
    await expect(ich).toBeVisible()
    await page.getByRole('tab', { name: 'Gesamt' }).click()
    await expect(ich).toHaveText(vorher!)
    await page.keyboard.press('Escape')
    await knopf(page, 'Weiter').click()
    await expect(page.getByRole('heading', { name: 'Wach auf!' })).toBeVisible()
    expect((await gespeichert(page)).unlocked).toBe(11)
  })

  test('der Rückblick zeigt den Albtraum nicht', async ({ page }) => {
    const stand = standVor(14, best)
    stand.profile[0]!.kapitel = [11, 12, 13, 14]
    await zurKarte(page, stand)
    await page.keyboard.press('Escape')
    await knopf(page, 'Geschichte').click()
    // drei am Anfang, der Schluss des Hinwegs, Kapitel 11, der Schluss des Heimwegs
    await expect(page.getByRole('img', { name: 'Bild 1 von 6' })).toBeVisible()
  })
})

test('im Spiel: Wer nichts tut, wird zerfetzt und fängt von vorn an', async ({ page }) => {
  test.setTimeout(120_000)
  const meldungen = lausche(page)
  await tippeInsLevel(page, 12, standVor(12, {}))
  await page.evaluate(() => {
    window.__ronja!.spieleBand(12, [])
    window.__ronja!.tempo(4)
  })
  await expect(page.getByRole('dialog', { name: 'Zerfetzt!' })).toBeVisible({ timeout: 60_000 })
  await knopf(page, 'Von vorn').tap()
  await page.waitForFunction(() => {
    const s = window.__ronja!.zustand()
    return s && s.hearts === 3 && s.tick > 2 && s.tick < 400 && s.status === 'laeuft'
  })
  expect(meldungen).toEqual([])
})
