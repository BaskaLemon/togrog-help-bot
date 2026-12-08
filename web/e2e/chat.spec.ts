import { expect, test } from '@playwright/test';

test('answers a suggested question with its source', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'How much can I send per day?' }).click();

  const reply = page.getByTestId('bot-message').last();
  await expect(reply).toHaveAttribute('data-mode', 'quoted');
  await expect(reply).toContainText('5,000,000 ₮');
  await expect(reply).toContainText('Sources: [1] Limits › Daily transfer limit');
});

test('understands everyday wording, not just the article titles', async ({ page }) => {
  await page.goto('/');
  await page.getByLabel('Your question').fill('how much does a transfer cost');
  await page.getByRole('button', { name: 'Ask' }).click();
  await expect(page.getByTestId('bot-message').last()).toContainText('Are there any fees?');
});

test('says it does not know rather than making something up', async ({ page }) => {
  await page.goto('/');
  await page.getByLabel('Your question').fill('write me a poem about horses');
  await page.getByRole('button', { name: 'Ask' }).click();

  const reply = page.getByTestId('bot-message').last();
  await expect(reply).toHaveAttribute('data-mode', 'not_found');
  await expect(reply).toContainText('support@togrog.mn');
});

test('answers in Mongolian', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Өдөрт хэдэн төгрөг шилжүүлэх вэ?' }).click();
  await expect(page.getByTestId('bot-message').last()).toContainText('5,000,000 ₮');
});

test('follows a related question', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'I sent money to the wrong person' }).click();
  const first = page.getByTestId('bot-message').first();
  await expect(first).toContainText('Can I cancel a payment?');
  await first.getByRole('button').first().click();
  await expect(page.getByTestId('bot-message')).toHaveCount(2);
});
