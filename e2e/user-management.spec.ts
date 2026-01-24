import { test, expect } from '@playwright/test'

test.describe('User Management', () => {
  // Helper function to login
  async function login(page: any, email: string, password: string) {
    await page.goto('/auth/login')
    await page.fill('[name="email"]', email)
    await page.fill('[name="password"]', password)
    await page.click('button[type="submit"]')
    await expect(page).toHaveURL('/dashboard')
  }

  test.beforeEach(async ({ page }) => {
    // Login before each test
    await login(page, 'test@example.com', 'testpassword')
  })

  test('User can view their profile', async ({ page }) => {
    // Navigate to profile
    await page.click('text=Profile')
    await expect(page).toHaveURL('/profile')

    // Check profile information is displayed
    await expect(page.locator('text=test@example.com')).toBeVisible()
    await expect(page.locator('text=Test User')).toBeVisible()
    await expect(page.locator('[data-testid="username"]')).toContainText('testuser')
  })

  test('User can update their profile', async ({ page }) => {
    // Navigate to profile
    await page.goto('/profile')

    // Click edit button
    await page.click('text=Edit Profile')

    // Update profile information
    await page.fill('[name="fullName"]', 'Updated Test User')
    await page.fill('[name="bio"]', 'This is my updated bio')
    await page.fill('[name="phoneNumber"]', '+1234567890')

    // Save changes
    await page.click('button:has-text("Save Changes")')

    // Verify success message
    await expect(page.locator('text=Profile updated successfully')).toBeVisible()

    // Verify updated information
    await expect(page.locator('text=Updated Test User')).toBeVisible()
    await expect(page.locator('text=This is my updated bio')).toBeVisible()
  })

  test('User can change password', async ({ page }) => {
    // Navigate to settings
    await page.goto('/settings/security')

    // Fill password change form
    await page.fill('[name="currentPassword"]', 'testpassword')
    await page.fill('[name="newPassword"]', 'NewSecurePassword123!')
    await page.fill('[name="confirmNewPassword"]', 'NewSecurePassword123!')

    // Submit form
    await page.click('button:has-text("Change Password")')

    // Verify success message
    await expect(page.locator('text=Password changed successfully')).toBeVisible()

    // Verify user is logged out
    await expect(page).toHaveURL('/auth/login')
    await expect(page.locator('text=Please login with your new password')).toBeVisible()

    // Verify can login with new password
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'NewSecurePassword123!')
    await page.click('button[type="submit"]')
    await expect(page).toHaveURL('/dashboard')
  })

  test('User can upload profile picture', async ({ page }) => {
    // Navigate to profile
    await page.goto('/profile')

    // Click change photo button
    await page.click('text=Change Photo')

    // Upload file
    const fileChooserPromise = page.waitForEvent('filechooser')
    await page.click('[data-testid="upload-button"]')
    const fileChooser = await fileChooserPromise
    await fileChooser.setFiles('e2e/fixtures/test-avatar.jpg')

    // Wait for upload
    await expect(page.locator('text=Photo uploaded successfully')).toBeVisible()

    // Verify new avatar is displayed
    await expect(page.locator('[data-testid="profile-picture"]')).toHaveAttribute('src', /.*\.(jpg|png)/)
  })

  test('User can delete their account', async ({ page }) => {
    // Navigate to settings
    await page.goto('/settings/account')

    // Click delete account
    await page.click('text=Delete Account')

    // Confirm deletion in modal
    await expect(page.locator('text=Are you sure you want to delete your account?')).toBeVisible()

    // Type confirmation
    await page.fill('[name="confirmation"]', 'DELETE')

    // Enter password
    await page.fill('[name="password"]', 'testpassword')

    // Confirm deletion
    await page.click('button:has-text("Delete My Account")')

    // Verify account deleted
    await expect(page).toHaveURL('/')
    await expect(page.locator('text=Your account has been deleted')).toBeVisible()

    // Verify cannot login anymore
    await page.goto('/auth/login')
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'testpassword')
    await page.click('button[type="submit"]')
    await expect(page.locator('text=Invalid email or password')).toBeVisible()
  })

  test('User can manage email preferences', async ({ page }) => {
    // Navigate to settings
    await page.goto('/settings/notifications')

    // Toggle email preferences
    await page.uncheck('[name="marketingEmails"]')
    await page.check('[name="securityAlerts"]')
    await page.check('[name="productUpdates"]')

    // Save preferences
    await page.click('button:has-text("Save Preferences")')

    // Verify success
    await expect(page.locator('text=Preferences updated')).toBeVisible()

    // Reload and verify persistence
    await page.reload()
    await expect(page.locator('[name="marketingEmails"]')).not.toBeChecked()
    await expect(page.locator('[name="securityAlerts"]')).toBeChecked()
    await expect(page.locator('[name="productUpdates"]')).toBeChecked()
  })

  test('User can view login history', async ({ page }) => {
    // Navigate to security settings
    await page.goto('/settings/security')

    // Click on login history
    await page.click('text=Login History')

    // Verify login history is displayed
    await expect(page.locator('text=Recent Login Activity')).toBeVisible()
    await expect(page.locator('[data-testid="login-entry"]')).toHaveCount(5)

    // Check details of a login entry
    const firstEntry = page.locator('[data-testid="login-entry"]').first()
    await expect(firstEntry).toContainText('Chrome')
    await expect(firstEntry).toContainText(/\d+\.\d+\.\d+\.\d+/) // IP address
  })

  test('User can enable two-factor authentication', async ({ page }) => {
    // Navigate to security settings
    await page.goto('/settings/security')

    // Click enable 2FA
    await page.click('text=Enable Two-Factor Authentication')

    // Verify QR code is displayed
    await expect(page.locator('[data-testid="qr-code"]')).toBeVisible()

    // Enter verification code (mock)
    await page.fill('[name="verificationCode"]', '123456')

    // Submit
    await page.click('button:has-text("Verify and Enable")')

    // Verify 2FA enabled
    await expect(page.locator('text=Two-factor authentication enabled')).toBeVisible()
    await expect(page.locator('text=Enabled').first()).toBeVisible()

    // Verify backup codes are shown
    await expect(page.locator('text=Backup Codes')).toBeVisible()
    await expect(page.locator('[data-testid="backup-code"]')).toHaveCount(8)
  })
})