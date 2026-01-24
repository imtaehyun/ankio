import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
  })

  test('User can register a new account', async ({ page }) => {
    // Navigate to registration page
    await page.click('text=Sign Up')
    await expect(page).toHaveURL('/auth/register')

    // Fill registration form
    await page.fill('[name="email"]', 'newuser@example.com')
    await page.fill('[name="username"]', 'newuser123')
    await page.fill('[name="password"]', 'SecurePassword123!')
    await page.fill('[name="confirmPassword"]', 'SecurePassword123!')
    await page.fill('[name="fullName"]', 'New Test User')

    // Submit form
    await page.click('button[type="submit"]')

    // Verify registration success
    await expect(page).toHaveURL('/auth/verify-email')
    await expect(page.locator('text=Please check your email')).toBeVisible()
  })

  test('User can login with valid credentials', async ({ page }) => {
    // Navigate to login page
    await page.click('text=Login')
    await expect(page).toHaveURL('/auth/login')

    // Fill login form
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'testpassword')

    // Submit form
    await page.click('button[type="submit"]')

    // Verify successful login
    await expect(page).toHaveURL('/dashboard')
    await expect(page.locator('text=Welcome back')).toBeVisible()
  })

  test('User cannot login with invalid credentials', async ({ page }) => {
    // Navigate to login page
    await page.click('text=Login')

    // Fill login form with invalid credentials
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'wrongpassword')

    // Submit form
    await page.click('button[type="submit"]')

    // Verify error message
    await expect(page.locator('text=Invalid email or password')).toBeVisible()
    await expect(page).toHaveURL('/auth/login')
  })

  test('User can logout', async ({ page }) => {
    // First login
    await page.goto('/auth/login')
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'testpassword')
    await page.click('button[type="submit"]')

    // Wait for dashboard
    await expect(page).toHaveURL('/dashboard')

    // Click logout
    await page.click('text=Logout')

    // Verify logout
    await expect(page).toHaveURL('/')
    await expect(page.locator('text=Login')).toBeVisible()
  })

  test('User can reset password', async ({ page }) => {
    // Navigate to login page
    await page.goto('/auth/login')

    // Click forgot password
    await page.click('text=Forgot password?')
    await expect(page).toHaveURL('/auth/forgot-password')

    // Enter email
    await page.fill('[name="email"]', 'test@example.com')
    await page.click('button[type="submit"]')

    // Verify success message
    await expect(page.locator('text=Password reset email sent')).toBeVisible()
  })

  test('Protected routes redirect to login when not authenticated', async ({ page }) => {
    // Try to access protected route
    await page.goto('/dashboard')

    // Should redirect to login
    await expect(page).toHaveURL('/auth/login')
    await expect(page.locator('text=Please login to continue')).toBeVisible()
  })

  test('Token refresh works correctly', async ({ page }) => {
    // Login
    await page.goto('/auth/login')
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'testpassword')
    await page.click('button[type="submit"]')

    // Wait for dashboard
    await expect(page).toHaveURL('/dashboard')

    // Wait for token to expire (mock scenario)
    // In real test, you might need to wait or manipulate time
    await page.evaluate(() => {
      // Clear access token to simulate expiration
      localStorage.removeItem('access_token')
    })

    // Make an API call that should trigger refresh
    await page.click('text=Profile')

    // Should still be logged in after refresh
    await expect(page).toHaveURL('/profile')
    await expect(page.locator('text=test@example.com')).toBeVisible()
  })

  test('Registration form validation works', async ({ page }) => {
    await page.goto('/auth/register')

    // Try to submit empty form
    await page.click('button[type="submit"]')

    // Check validation messages
    await expect(page.locator('text=Email is required')).toBeVisible()
    await expect(page.locator('text=Username is required')).toBeVisible()
    await expect(page.locator('text=Password is required')).toBeVisible()

    // Test invalid email
    await page.fill('[name="email"]', 'invalid-email')
    await page.click('button[type="submit"]')
    await expect(page.locator('text=Invalid email format')).toBeVisible()

    // Test weak password
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', '123')
    await page.click('button[type="submit"]')
    await expect(page.locator('text=Password must be at least 8 characters')).toBeVisible()

    // Test password mismatch
    await page.fill('[name="password"]', 'SecurePassword123!')
    await page.fill('[name="confirmPassword"]', 'DifferentPassword123!')
    await page.click('button[type="submit"]')
    await expect(page.locator('text=Passwords do not match')).toBeVisible()
  })
})